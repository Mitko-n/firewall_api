# Behavior Matrix

This document outlines the behavior of CRUD and settings methods in the firewall_api SDK.

## Legend

| Symbol | Meaning |
|--------|---------|
| **overwrite** | New value replaces old value |
| **add** | New key/value is inserted |
| **preserve** | Existing value kept unchanged |
| **remove** | Key/value is deleted |
| **—** | Key does not exist; nothing happens |
| **n/a** | Not applicable for this method |

## Key Presence Matrix

- **new** = the key in the data you pass to the method
- **old** = the key in the existing entity on the firewall

| Key in your data | Key on firewall | `update()` | `replace()` | `create_settings()` | `update_settings()` | `delete_settings()` |
|------------------|-----------------|-----------|------------|---------------------|---------------------|---------------------|
| present | present | **overwrite** | **overwrite** | **preserve** — will NOT overwrite | **overwrite** | **remove** |
| present | missing | **add** | **add** | **add** | **skip** — will NOT add new keys | **skip** — nothing to remove |
| missing | present | **preserve** | **dropped** — not preserved | **preserve** | **preserve** | **preserve** |
| missing | missing | — | — | — | — | — |

- **`update()`** — merge: overwrites present keys, adds missing keys, preserves untouched keys.
- **`replace()`** — full replacement; overwrites and adds, nothing is preserved.
- **`..._settings()` methods** — each do only one thing: create (add), update (change), delete (remove).

## Entity-Level Methods

| Method | Behavior | Requires Existing Entity | API Operation |
|--------|----------|--------------------------|---------------|
| `create()` | Sends data as-is; creates new entity | No | `Set operation="add"` |
| `read()` | Retrieves entity/entities; no modification | No | `Get` |
| `update()` | Merge: overwrites present, adds missing, preserves untouched | Yes | `read` → `_entity_merge()` → `Remove` → `Set operation="add"` |
| `replace()` | Full replacement: overwrites everything (see below) | No | `read` (optional) → (delete if exists) → `Set operation="add"` |
| `delete()` | Removes entity entirely by name | Yes | `Remove` |

### `update()` — Merge Update

`update()` deep-merges your data into the existing firewall entity.

1. **Read** — fetches current entity by `Name`
2. **Merge** — applies deep-merge logic:
   - Keys you provide that already exist → **overwritten** with your value
   - Keys you provide that don't exist → **added**
   - Keys you don't provide → **preserved** from the existing entity
3. **Delete + Create** — removes old entity and recreates with the merged result

Requires entity to exist. Preserves all keys you don't touch.

### `replace()` — Full Replacement

`replace()` sends **only your data** without merging — you control the entire entity.

1. **Read** (optional) — checks if entity exists
2. **Delete if exists** — removes the old entity
3. **Create** — sends your data as-is

Result: you get exactly what you provided, nothing more. Keys you don't provide are **not** preserved. Does not require entity to exist (upsert semantics).

> **Difference from `update()`:** `update()` preserves all keys you don't mention; `replace()` drops them.

## Settings Methods

Operate on keys **inside** an existing entity. All three read → modify → write using `Set operation="update"`.

| Method | Intent | Adds new keys? | Overwrites existing? | Removes values? |
|--------|--------|---------------|----------------------|-----------------|
| `create_settings()` | Add missing values only | Yes | No | No |
| `update_settings()` | Change existing values only | No | Yes | No |
| `delete_settings()` | Remove specific values | No | No | Yes |

## Method Selection Guide

| Use case | Method | Why |
|----------|--------|-----|
| Change specific fields, add new ones, preserve everything else | `update()` | Merge: overwrites + adds + preserves |
| Change only existing fields, don't add new ones | `update_settings()` | Strict change-only; skips keys that don't exist |
| Overwrite entire entity with your exact data | `replace()` | Full replacement; drops anything you don't provide |
| Create new entity | `create()` | Fails if entity already exists |
| Create only if specific values don't exist | `create_settings()` | Add-only; won't overwrite existing keys |
| Remove specific item from a list field | `delete_settings()` | Only way to remove without full replacement |
| Delete entire entity | `delete()` | Removes by name |

---

## Summary Table: All Methods by Entity State

| Method | Entity exists | Entity missing | Effect |
|--------|--------------|----------------|--------|
| `create()` | error | creates | — |
| `read()` | reads | reads (empty or error) | — |
| `update()` | merge: overwrite + add | **error** | Preserves untouched keys |
| `replace()` | delete + create | creates | Only your data, nothing preserved |
| `delete()` | deletes | error | — |
| `create_settings()` | add missing keys | **error** | Requires existing entity |
| `update_settings()` | change existing keys | **error** | Requires existing entity |
| `delete_settings()` | remove specified keys | **error** | Requires existing entity |

> Always test in a development environment before production use.



