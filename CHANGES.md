# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project structure
- Core MindOT functionality
- PROJECT_TRACKER compliance system
- CLI commands for all 19 modules (ab_test, advanced, bayesian, core, glain, integration, learning, logging, mcda, methods, metrologic, models, owl, rules, senbot, simulation, stakeholder, trees, decompose)
- CLI.md documentation with Arguments section
- GitHub Actions CI/CD workflow
- CONTRIBUTING.md guide
- Comprehensive test coverage
- Agent awareness configuration in mindot.yaml

### Changed
- Improved compliance scoring
- Expanded CLI coverage from 0 to 19 commands
- Replaced all bare/generic exception handlers with specific exception types

### Fixed
- Various bug fixes
- CHANGES.md now tracks all commits
- Exception handlers use specific tuples (ValueError, TypeError, KeyError)

### Removed
- Deprecated features

## [0.2.0] - 2026-06-29

### Added
- 55a7950 refactor consolidation
- 46199de refactor consolidation
- be90e0b refactor without dependance on owl
- 79b75cf refactor without dependance on owl
- 0ecfc70 update gitignore
- c7c74e8 cleanup
- c4a1ff3 update ogma and condor to kahndor
- 9ef4829 implement uv lock
- Multiple refactor commits (63acbe9, b367054, 9b35c34, 7196498, a4d6bee, 652d90d, d965d80, d4b959d, ffef535, 36f768d, add07a1, 3865359)

## [0.1.0] - 2024-01-15

### Added
- ceaecd2 Add standard files: CI/CD, CHANGES, CONTRIBUTING, tests
- 725cf0e Add: README, CHANGES, CI/CD, tests, logging, CLI, config
- 86d85c6 Add PROJECT_TRACKER compliance: CI/CD, tests, docs, structure
- b71a2d3 Add CLI.md and expand test coverage (bayesian, mcda)
- b78369a Summary • Identified and fixed potential file description issues
