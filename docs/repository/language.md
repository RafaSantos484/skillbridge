# Language

## Decision

Documentation, code, templates, commit messages and pull request text are in English with American spelling.

## Reasons

The repository holds instructions that contributors review and agents read, so every reader needs the same language. The contribution rules and the templates are written in English, and the commit and pull request conventions use English summaries. A second language would need its own copy of each rule and template, and the copies would drift apart. American spelling is fixed so that every document spells a term the same way.

The project owner chose English with American spelling. This document states the reasons for that choice, so they do not depend on the original request.

## Alternatives weighed

- Portuguese. Rejected: every rule and template would need a Portuguese copy, and two copies of the same rule drift apart.
- Mixed languages. Rejected: each document would need its own language rule, and a reviewer would have to decide each document's language by hand.

## Consequences

- Contributors write documentation, code, templates, commit messages and pull request text in English with American spelling.
- Nothing in the repository checks the language or the spelling. See [validation and CI](validation-and-ci.md).
