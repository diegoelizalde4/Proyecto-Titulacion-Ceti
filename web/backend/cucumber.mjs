// Configuración de Cucumber (BDD). Los steps importan el app compilado en dist/,
// por eso `test:bdd` corre `npm run build` antes.
export default {
  paths: ["tests/bdd/features/**/*.feature"],
  import: ["tests/bdd/steps/**/*.mjs"],
  format: ["summary"],
};
