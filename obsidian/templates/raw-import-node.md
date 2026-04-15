---
# RAW IMPORT NODE TEMPLATE
# Save as: ironspec/templates/raw-import-node.md
# Obsidian template — fill fields on import, do not edit manually after creation
id: raw-{{source_tool}}-{{repo_slug}}-{{date:YYYYMMDDHHmmss}}
type: external-spec
source_tool: "{{source_tool}}"
source_files:
  - "{{source_file}}"
imported_at: "{{date:YYYY-MM-DDTHH:mm:ssZ}}"
checksums:
  primary: ""
format_version: ""
tags:
  - raw-import
  - "{{source_tool}}"
---

# Raw Import: {{title}}

Source: `{{source_file}}`
Tool: {{source_tool}}
Imported: {{date:YYYY-MM-DD HH:mm}}

## Notes

> This is a raw import node. Do not edit. It is the provenance anchor
> for IR nodes derived from it. If the source spec changes, re-run the
> parser and create a new raw import node.

## Derived IR Nodes

```dataview
LIST
FROM ""
WHERE derived_from = this.id
```

## Drift Status

```dataview
TABLE imported_at, last_validated, status
FROM ""
WHERE derived_from = this.id
SORT imported_at DESC
```
