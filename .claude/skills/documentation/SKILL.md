# Skill: /documentation

## Purpose
Automatically analyze code changes and update project documentation (README.md, CHANGELOG.md, docs/) to keep them synchronized with implementation.

## When to Trigger
Run this skill at the end of EVERY task/feature implementation, before considering the task complete.

## Process

### 1. Analyze Changes
```bash
# Get list of changed files since develop
git diff develop --name-only

# Get diff for each changed file
git diff develop -- <file>
```

### 2. Identify Documentation Impact
For each changed file, determine if it affects:
- [ ] **User-facing commands** → Update README.md Commands Reference
- [ ] **CLI options/flags** → Update README.md command examples
- [ ] **New features** → Add to README.md Features + Commands Reference
- [ ] **Behavior changes** → Update README.md behavior descriptions
- [ ] **Breaking changes** → Update CHANGELOG.md + README.md migration notes
- [ ] **New dependencies** → Update README.md Requirements
- [ ] **Architecture changes** → Update README.md Architecture section
- [ ] **Test changes** → Update README.md Testing Guide

### 3. Update Files

#### README.md
- Commands Reference: Add/update command documentation with:
  - Description
  - Syntax/options
  - Examples
  - Output samples
  - Exit codes
- Testing Guide: Add test cases for new commands
- Features: Update feature list

#### CHANGELOG.md (create if not exists)
Format: Keep a Changelog (https://keepachangelog.com/)
```
## [Unreleased]
### Added
- New feature X

### Changed
- Behavior change Y

### Fixed
- Bug fix Z
```

#### docs/ (if exists)
- Update technical documentation
- Update API references

### 4. Verify
- [ ] All examples in README.md execute correctly
- [ ] No documented features are missing implementation
- [ ] No implemented features are undocumented
- [ ] Exit codes match actual behavior
- [ ] Command syntax matches CLI parser

### 5. Report
Output summary of documentation changes made.

## Rules
1. **Never** document features not implemented
2. **Never** rewrite documentation unnecessarily
3. **Always** verify examples work
4. **Explicitly state** if no documentation changes needed
5. **Task not complete** until documentation review performed

## Integration
This skill should be called via `/documentation` at the end of each task.
Can be combined with a Stop Hook for automatic enforcement.