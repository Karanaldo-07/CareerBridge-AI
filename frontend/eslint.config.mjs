import ts from 'typescript-eslint'
import hooks from 'eslint-plugin-react-hooks'
export default [
  { ignores: ['node_modules/**', 'dist/**', 'public-demo/**'] },
  {
    files: ['*.mjs', '*.ts', '*.tsx', 'showcase/*.tsx'],
    languageOptions: { parser: ts.parser },
    plugins: { 'react-hooks': hooks, '@typescript-eslint': ts.plugin },
    rules: {
      'no-constant-condition': 'error',
      'no-unreachable': 'error',
      'no-dupe-keys': 'error',
      'no-unused-expressions': 'error',
      'no-unsafe-finally': 'error',
      'no-fallthrough': 'error',
      'no-debugger': 'error',
      'no-eval': 'error',
      '@typescript-eslint/no-unused-vars': 'error',
      'react-hooks/rules-of-hooks': 'error',
      'react-hooks/exhaustive-deps': 'error',
    },
  },
]
