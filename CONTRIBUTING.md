# Contributing to IoT Sensor Analytics Engine

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Code of Conduct

Please be respectful and constructive in all interactions with other contributors.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork locally:**
   ```bash
   git clone https://github.com/your-username/IoT-Sensor-Analytics-Engine.git
   cd IoT-Sensor-Analytics-Engine
   ```

3. **Create a branch** for your feature:
   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Set up development environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## Development Workflow

### Code Style

- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings to all functions:
  ```python
  def scan_sensor(port: str, num_readings: int) -> list:
      """
      Captures spectral readings from AS7265x sensor.
      
      Args:
          port: Serial port (e.g., '/dev/ttyACM0')
          num_readings: Number of measurements to average
          
      Returns:
          List of 18 channel values (A—L)
      """
  ```

### Testing

Before submitting a PR, test your changes:

```bash
# Run unit tests
pytest tests/

# Check code style
flake8 *.py
black --check *.py

# Type checking
mypy *.py
```

### Documentation

- Update README.md if adding features
- Update ARCHITECTURE.md if changing system design
- Update GETTING_STARTED.md if changing setup procedures
- Add inline comments for complex logic

## Submitting Changes

1. **Commit with clear messages:**
   ```bash
   git commit -m "Add feature: descriptive message"
   ```

2. **Push to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

3. **Create a Pull Request:**
   - Describe what you changed
   - Explain why the change is needed
   - Reference any related issues

4. **Respond to review comments** and make requested changes

## Areas for Contribution

### High Priority
- [ ] Web frontend improvements (React/Vue dashboard)
- [ ] Advanced ML models (XGBoost, neural networks)
- [ ] Edge deployment (TensorFlow Lite, MobileNet)
- [ ] Sensor calibration utilities
- [ ] Cloud integration (AWS S3, GCP Firestore)

### Medium Priority
- [ ] Additional hardware support (new sensors)
- [ ] Data visualization enhancements
- [ ] API documentation (OpenAPI/Swagger)
- [ ] Performance optimization
- [ ] Multi-sensor fusion

### Help Wanted
- [ ] Documentation improvements
- [ ] Bug fixes
- [ ] Translation support
- [ ] Tutorial content

## Bug Reports

Found a bug? Please create an Issue with:

1. **Description:** What went wrong?
2. **Reproduction steps:** How to reproduce the issue
3. **Expected behavior:** What should happen
4. **Actual behavior:** What actually happened
5. **Environment:** Python version, OS, hardware setup
6. **Logs:** Error messages and stack traces

## Feature Requests

Have an idea? Please create an Issue with:

1. **Description:** What feature would you like?
2. **Use case:** Why is this useful?
3. **Proposed solution:** How should it work?
4. **Alternatives:** Any other approaches?

## License

By contributing, you agree that your contributions be licensed under the MIT License.

## Questions?

- Open an Issue for questions
- Check existing Issues and PRs first
- Refer to [ARCHITECTURE.md](ARCHITECTURE.md) for system design

---

Thank you for contributing! 🙏
