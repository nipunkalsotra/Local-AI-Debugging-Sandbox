# Use a lightweight Python Linux image
FROM python:3.9-slim

# Create a secure working directory
WORKDIR /app

# Create a non-root user (Standard security practice)
RUN useradd -m sandboxuser
USER sandboxuser

# Keep the container running so we can inject code into it
CMD ["tail", "-f", "/dev/null"]