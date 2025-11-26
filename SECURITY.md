# Security Policy

## Supported Versions

Currently supported versions:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

If you discover a security vulnerability, please email security@socrates-framework.dev (or create a private security advisory on GitHub).

**Please do not create public issues for security vulnerabilities.**

We will respond within 48 hours and work with you to resolve the issue.

## Security Best Practices

### API Keys

- **NEVER** commit API keys to version control
- Store all API keys in `.env` file (which is gitignored)
- Use different API keys for development and production
- Rotate API keys regularly
- Use environment-specific key management in production

### Django Settings

- Set `DEBUG=False` in production
- Use a strong, unique `SECRET_KEY` in production
- Configure `ALLOWED_HOSTS` appropriately
- Use HTTPS in production
- Enable CSRF protection (already enabled)

### Database

- Use PostgreSQL or another production database in production (not SQLite)
- Regularly backup your database
- Use strong database passwords
- Restrict database access

### Dependencies

- Regularly update dependencies: `pip install --upgrade -r requirements.txt`
- Monitor security advisories
- Use tools like `safety` to check for known vulnerabilities

### Production Deployment

- Use a production WSGI server (Gunicorn, uWSGI)
- Set up proper logging and monitoring
- Use a reverse proxy (Nginx, Apache)
- Implement rate limiting
- Set up SSL/TLS certificates
- Configure firewall rules

### LLM Provider Security

- Monitor API usage and costs
- Set usage limits on your API keys
- Be aware of data sent to LLM providers
- Review provider privacy policies
- Consider using dedicated API keys per environment

## Responsible Disclosure

We appreciate responsible disclosure of security issues. We will:

1. Acknowledge receipt within 48 hours
2. Provide regular updates on the fix progress
3. Credit you in the security advisory (if desired)
4. Release a patch as soon as possible

Thank you for helping keep Socrates secure! 🔒
