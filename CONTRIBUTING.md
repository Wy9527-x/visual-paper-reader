# Contributing

Thank you for improving Visual Paper Reader.

1. Open an issue describing the problem or feature and its benefit to paper comprehension.
2. Fork the repository, create a feature branch, and make one focused change.
3. Add or adjust tests for renderer, validation, asset embedding, or interaction behavior.
4. Run:

   ```bash
   python3 -m unittest discover -s tests -v
   python3 scripts/build_reader.py --input examples/illustrative-uav-paper/paper.json --output dist/demo.html
   python3 scripts/validate_reader.py dist/demo.html
   python3 scripts/validate_skill.py .
   ```

5. Include before/after screenshots if you change visual design, ideally on desktop and mobile.
6. Submit a Pull Request that explains your approach, evidence, risks, and any compatibility issues.

Avoid adding copyrighted papers, proprietary fonts, unlicensed figures, private user data, or invented scientific measurements. Any factual figure must include its original source and usage-rights statement.

Code and project documentation are licensed under MIT. Third-party content remains under its own license.
