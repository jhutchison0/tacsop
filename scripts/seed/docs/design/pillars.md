# Design Pillars

A change that breaks a pillar needs a stated reason. Replace or extend these with this project's own.

## Simplicity First

Make every change as small as it can be. Violation: a framework built to solve one problem once.

## Shift-Left Testing

Write the failing test before the code. Violation: a module merged with no test.

## Config-Driven

Tunable values live in `config/project.yaml`; secrets live in `.env`. Violation: a retry count written into a function.
