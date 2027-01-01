# Development workflow

- Use English for code, documentation, issues and pull requests. Maintain Polish and English Home Assistant translations together.
- Link every change to a local issue. Work on topic branches and submit pull requests for owner review. Never merge, enable auto-merge or push to main directly.
- Run offline tests with synthetic data. Report checks run and checks still pending.
- Use only the designated HA Lab on A8 for integration testing. Verify the target identity before writes. Do not deploy to production.
- Keep credentials, cookies, raw traffic, meter IDs, customer data and internal network details out of Git, logs and issues.
- Keep this integration independently installable. Consider a shared library only after both projects have compatible tests.
