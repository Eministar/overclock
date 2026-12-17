import parser from '@typescript-eslint/parser'
import ts from '@typescript-eslint/eslint-plugin'
export default [{files:['src/**/*.ts'],languageOptions:{parser},plugins:{'@typescript-eslint':ts},rules:{'@typescript-eslint/no-unused-vars':'error','@typescript-eslint/no-explicit-any':'error','no-debugger':'error'}}]
