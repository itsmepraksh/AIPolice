# Security and privacy

- Limit accepted file formats and maximum upload size.
- Validate file contents, not only the filename extension.
- Store uploads outside the public web directory.
- Use parameterized database queries and environment variables for credentials.
- Restrict access to case records.
- Keep logs free of image data and sensitive metadata.
- Set a documented deletion period for temporary files and case records.
- Use synthetic or public test images during development.
- Keep PostgreSQL and pgAdmin bound to the local development environment.
