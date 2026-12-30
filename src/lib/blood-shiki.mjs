// Reference-only TextMate grammar for the site's Blood examples.
// Uses the same GitHub Light token roles as the native Blood lexer.
// This is a limited documentation grammar, not a Blood parser.
export default {
  name: "blood",
  scopeName: "source.blood",
  displayName: "Blood",
  patterns: [
    { name: "comment.line.double-slash.blood", match: "//.*$" },
    { name: "comment.block.blood", begin: "/\\*", end: "\\*/" },
    { name: "string.quoted.double.blood", begin: '"', end: '"', patterns: [{ match: "\\\\.", name: "string.quoted.double.blood" }] },
    { name: "keyword.control.blood", match: "@[A-Za-z_][A-Za-z0-9_]*|\\b(?:pub|priv|fn|let|mut|if|else|while|for|in|return|match|break|continue|namespace|import|struct|enum|impl|trait|needs|fails|provide|unsafe|const)\\b" },
    { name: "constant.language.blood", match: "\\b(?:true|false)\\b" },
    { name: "constant.numeric.blood", match: "\\b(?:0[xX][0-9A-Fa-f]+|[0-9]+(?:\\.[0-9]+)?)(?:[iu](?:8|16|32|64|128)|f(?:32|64))?\\b" },
    { name: "entity.name.type.blood", match: "\\b(?:[iu](?:8|16|32|64|128)|f(?:32|64)|bool|str|[A-Z][A-Za-z0-9_]*)\\b" },
    { name: "entity.name.function.blood", match: "\\b[A-Za-z_][A-Za-z0-9_]*(?=\\s*\\()" },
    { name: "keyword.operator.blood", match: "->|=>|==|!=|<=|>=|&&|\\|\\||[=+*/%<>!&|^-]" }
  ],
}
