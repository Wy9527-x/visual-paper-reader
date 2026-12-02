# Security Policy

The public-preview renderer is a local, offline-first JSON-to-HTML utility. The Python builder does not fetch remote URLs or execute code in the JSON input. Opening HTML containing `remote_image` figures causes the browser to contact those HTTPS image hosts; inspect the source URLs before viewing or sharing such output. Still, do not put untrusted PDFs, scripts, credentials or private documents into the public repository.

Please avoid publicly posting reports involving secrets. Contact the maintainers through a private GitHub security advisory after the repository has been created; until then, avoid including sensitive details in issues.

Security-sensitive changes should consider: HTML escaping, URL protocol restrictions, asset path traversal, PDF parsing with optional third-party dependencies, and browser script integrity.
