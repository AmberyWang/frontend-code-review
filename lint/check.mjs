// Reads only committed blobs. Never loads config files or plugins from the reviewed repo.
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { extname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { ESLint } from 'eslint'
import vue from 'eslint-plugin-vue'
import hooks from 'eslint-plugin-react-hooks'
import ts from '@typescript-eslint/parser'
import vueParser from 'vue-eslint-parser'
import globals from 'globals'
import stylelint from 'stylelint'
import html from 'postcss-html'
import scss from 'postcss-scss'

const repo = resolve(process.argv[2] || '.')
const cwd = fileURLToPath(new URL('.', import.meta.url))
process.chdir(cwd)
const plan = JSON.parse(readFileSync(0, 'utf8'))
if (![plan.base, plan.head].every(x => /^[a-f0-9]{40}([a-f0-9]{24})?$/.test(x))) {
  throw new Error('Expected a JSON plan with resolved commits')
}
function git(...args) {
  return execFileSync('git', ['--no-pager', '--literal-pathspecs', ...args],
    { cwd: repo, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 })
}
const head = new Set(git('ls-tree', '--name-only', '-r', '-z', plan.head).split('\0'))
const candidates = []
const skipped = []
const errors = []
const checked = []
const jsRules = {
  'no-undef': 'FE-JS-001', 'no-unsafe-finally': 'FE-JS-004',
  'no-unsafe-optional-chaining': 'FE-JS-025', 'no-fallthrough': 'FE-JS-026',
  'use-isnan': 'FE-JS-010', 'vue/no-side-effects-in-computed-properties': 'FE-VUE-009',
  'vue/no-use-v-if-with-v-for': 'FE-VUE-021', 'react-hooks/rules-of-hooks': 'FE-REACT-001',
  'react-hooks/exhaustive-deps': 'FE-REACT-003'
}
const cssRules = {
  'declaration-block-no-duplicate-properties': 'FE-CSS-005',
  'property-no-unknown': null, 'color-no-invalid-hex': null, 'block-no-empty': null
}
const css = {
  'declaration-block-no-duplicate-properties': [true, { ignore: ['consecutive-duplicates-with-different-values'] }],
  'property-no-unknown': true, 'color-no-invalid-hex': true, 'block-no-empty': true
}
function changedLines(path) {
  const diff = git('diff', '--no-color', '--no-textconv', '--no-ext-diff', '--no-renames',
    '--unified=0', plan.base, plan.head, '--', path)
  return [...diff.matchAll(/^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@/gm)]
    .map(([, line, count]) => [+line, +line + Number(count ?? 1)])
}
const engines = new Map()
function engine(isVue, isTS, react, commonJS) {
  const key = [isVue, isTS, react, commonJS].join('/')
  if (!engines.has(key)) {
    const rules = Object.fromEntries(Object.keys(jsRules).filter(name =>
      (!name.startsWith('vue/') || isVue) && (!name.startsWith('react-hooks/') || react)
      && !(isTS && name === 'no-undef')).map(name => [name, 'error']))
    const languageOptions = {
      sourceType: commonJS ? 'commonjs' : 'module',
      globals: { ...globals.browser, ...(commonJS ? globals.node : {}) },
      parserOptions: { ecmaFeatures: { jsx: true }, ...(isVue && isTS ? { parser: ts } : {}) }
    }
    if (isVue || isTS) languageOptions.parser = isVue ? vueParser : ts
    engines.set(key, new ESLint({ cwd, ignore: false, overrideConfigFile: true,
      allowInlineConfig: false, overrideConfig: [{ files: ['**/*.*'], languageOptions,
        plugins: { vue, 'react-hooks': hooks }, rules }] }))
  }
  return engines.get(key)
}

for (const { path, rules } of plan.files) {
  const ext = extname(path).toLowerCase()
  const isVue = ext === '.vue'
  const js = isVue || /^\.[cm]?[jt]sx?$/.test(ext)
  const style = isVue || ['.css', '.scss', '.html'].includes(ext)
  if (!head.has(path) || !(js || style)) {
    skipped.push(path)
    continue
  }
  const ranges = changedLines(path)
  const code = git('cat-file', 'blob', plan.head + ':' + path)
  const file = 'review' + ext
  function report(tool, rule, line, column, id, failure = false) {
    if (failure || !rule) {
      errors.push({ path, tool, line, column, rule: rule || 'parse' })
      return
    }
    if (id && plan.disabled.includes(id)) return
    candidates.push({ path, tool, line, column, rule, id: id || null,
      override: plan.overrides[id], changed: ranges.some(([a, b]) => a <= line && line < b) })
  }
  if (js) {
    const typed = isVue ? /<script[^>]*\blang=['"]tsx?['"]/i.test(code) : /\.[cm]?tsx?$/.test(ext)
    const eslint = engine(isVue, typed, rules.includes('react'), ['.cjs', '.cts'].includes(ext))
    const [result] = await eslint.lintText(code, { filePath: file })
    for (const m of result.messages) report('eslint', m.ruleId, m.line, m.column, jsRules[m.ruleId], m.fatal)
    checked.push({ path, tool: 'eslint' })
  }
  if (style) {
    const syntax = ext === '.css' ? undefined : ext === '.scss' ? scss : html({ scss })
    const { results } = await stylelint.lint({ code, codeFilename: resolve(cwd, file),
      config: { rules: css }, customSyntax: syntax, ignoreDisables: true, allowEmptyInput: true })
    for (const result of results) {
      for (const w of result.warnings) report('stylelint', w.rule, w.line, w.column,
        cssRules[w.rule], w.rule === 'CssSyntaxError' || w.rule === 'Unknown word')
      if (result.invalidOptionWarnings.length || result.parseErrors.length) errors.push({ path, tool: 'stylelint' })
    }
    checked.push({ path, tool: 'stylelint' })
  }
}
console.log(JSON.stringify({ base: plan.base, head: plan.head, checked, skipped, errors, candidates }, null, 2))
if (errors.length) process.exitCode = 2
