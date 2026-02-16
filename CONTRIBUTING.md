# Contributing to University Admission Chatbot

First off, thank you for considering contributing to the University Admission Chatbot! It's people like you that make this project such a great tool.

---

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Process](#development-process)
- [Style Guidelines](#style-guidelines)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)

---

## 📜 Code of Conduct

This project and everyone participating in it is governed by our commitment to fostering an open and welcoming environment. By participating, you are expected to uphold this code.

### Our Standards

**Examples of behavior that contributes to a positive environment:**

- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Examples of unacceptable behavior:**

- The use of sexualized language or imagery
- Trolling, insulting/derogatory comments, and personal or political attacks
- Public or private harassment
- Publishing others' private information without explicit permission
- Other conduct which could reasonably be considered inappropriate in a professional setting

---

## 🚀 Getting Started

### Prerequisites

Before you begin, ensure you have:

- Python 3.8 or higher
- Git
- A GitHub account
- Basic understanding of Flask and Python
- Familiarity with vector databases (optional but helpful)

### Setting Up Your Development Environment

1. **Fork the repository**

   Click the "Fork" button at the top right of the repository page.

2. **Clone your fork**

   ```bash
   git clone https://github.com/YOUR-USERNAME/University-Admission-Chatbot.git
   cd University-Admission-Chatbot
   ```

3. **Add upstream remote**

   ```bash
   git remote add upstream https://github.com/Tejas-952007/University-Admission-Chatbot.git
   ```

4. **Create a virtual environment**

   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

5. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If available
   ```

6. **Set up environment variables**

   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

7. **Initialize vector database**

   ```bash
   python setup_rag.py
   ```

8. **Run the application**

   ```bash
   python app.py
   ```

   Open http://localhost:5001 to verify everything works.

---

## 💡 How Can I Contribute?

### Reporting Bugs

**Before submitting a bug report:**

- Check the [existing issues](https://github.com/Tejas-952007/University-Admission-Chatbot/issues) to avoid duplicates
- Collect information about the bug:
  - Stack trace (if applicable)
  - OS and browser version
  - Python version
  - Steps to reproduce

**How to submit a good bug report:**

Use the bug report template and include:

- **Clear and descriptive title**
- **Exact steps to reproduce the problem**
- **Expected behavior**
- **Actual behavior**
- **Screenshots** (if applicable)
- **Environment details**

**Example:**

```markdown
**Bug**: Vector search returns incorrect results

**Steps to reproduce:**
1. Start the application
2. Send query: "What are the admission fees?"
3. Observe the response

**Expected:** Relevant fee information
**Actual:** Generic greeting message

**Environment:**
- OS: Ubuntu 22.04
- Python: 3.10.12
- ChromaDB: 0.4.22
```

### Suggesting Enhancements

**Before submitting an enhancement suggestion:**

- Check if there's already a similar suggestion
- Determine if your idea fits the project scope

**How to submit a good enhancement suggestion:**

- **Use a clear and descriptive title**
- **Provide a detailed description** of the suggested enhancement
- **Explain why this enhancement would be useful** to most users
- **List any potential drawbacks or challenges**

**Example:**

```markdown
**Enhancement**: Add multi-language UI support

**Description:**
Currently, the chatbot responds in multiple languages but the UI is English-only. 
We should add support for Hindi, Spanish, and French UI translations.

**Benefits:**
- Better accessibility for international students
- Improved user experience for non-English speakers
- Competitive advantage

**Implementation ideas:**
- Use i18n library for translations
- Add language selector in header
- Store language preference in session
```

### Your First Code Contribution

**Good first issues:**

Look for issues labeled:
- `good first issue`
- `help wanted`
- `documentation`

**Example tasks for beginners:**

- Improving documentation
- Adding tests
- Fixing typos
- Adding knowledge base entries
- Improving UI/UX

---

## 🛠️ Development Process

### Branch Naming Convention

Use descriptive branch names:

```
feature/add-multilingual-support
bugfix/fix-vector-search-crash
docs/update-api-documentation
refactor/optimize-cache-logic
```

### Making Changes

1. **Create a feature branch**

   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**

   Write clean, documented code following our style guidelines.

3. **Test your changes**

   ```bash
   # Run the application
   python app.py
   
   # Test manually
   # Open http://localhost:5001 and verify functionality
   
   # If tests exist, run them
   pytest  # (when test suite is available)
   ```

4. **Commit your changes**

   ```bash
   git add .
   git commit -m "feat: add multilingual UI support"
   ```

5. **Push to your fork**

   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request**

   Go to the original repository and click "New Pull Request"

---

## 📝 Style Guidelines

### Python Code Style

We follow **PEP 8** with some modifications:

**Key principles:**

- Use 4 spaces for indentation (not tabs)
- Maximum line length: 100 characters
- Use descriptive variable names
- Add docstrings to all functions and classes
- Keep functions focused and small

**Example:**

```python
def query_vector_store(query: str, top_k: int = 3) -> list:
    """
    Query the vector store for relevant intents.
    
    Args:
        query (str): User's search query
        top_k (int): Number of results to return (default: 3)
    
    Returns:
        list: List of matching intents with similarity scores
    
    Raises:
        VectorSearchError: If the search fails
    """
    if not embedding_model or not vector_collection:
        logger.error("Vector store not initialized")
        return []
    
    try:
        query_embedding = embedding_model.encode([query]).tolist()
        results = vector_collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        return _format_results(results)
    except Exception as e:
        logger.error(f"Vector query failed: {e}")
        raise VectorSearchError(f"Search failed: {e}")
```

**Formatting tools:**

```bash
# Install formatters
pip install black isort flake8

# Format code
black app.py
isort app.py

# Check for issues
flake8 app.py
```

### JavaScript Code Style

- Use `const` and `let` instead of `var`
- Use meaningful variable names
- Add comments for complex logic
- Use async/await for asynchronous operations

**Example:**

```javascript
async function sendMessage() {
    const input = document.getElementById('userInput');
    const message = input.value.trim();

    if (!message) {
        console.warn('Empty message, ignoring');
        return;
    }

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, session_id: sessionId })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayMessage('bot', data.response);
    } catch (error) {
        console.error('Failed to send message:', error);
        displayError(error.message);
    }
}
```

### Documentation Style

- Use Markdown for documentation
- Include code examples
- Keep language clear and concise
- Use proper headings hierarchy

---

## 📌 Commit Guidelines

We follow **Conventional Commits** specification:

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `perf`: Performance improvement
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

**Good commits:**

```
feat(rag): add semantic caching for vector search

Implemented LRU cache for vector search results to reduce
ChromaDB queries and improve response time.

Closes #123
```

```
fix(api): handle rate limit errors gracefully

Added proper error handling for Gemini API rate limits with
fallback to local knowledge base.

Fixes #456
```

```
docs(readme): add deployment instructions

Added comprehensive deployment guide for AWS, Heroku, and
Docker environments.
```

**Bad commits:**

```
Updated stuff
```

```
Fixed bug
```

```
WIP
```

---

## 🔄 Pull Request Process

### Before Submitting

- [ ] Code follows the project's style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated (if applicable)
- [ ] No console warnings or errors
- [ ] Tested manually

### PR Template

Use this template when creating a pull request:

```markdown
## Description

Brief description of changes.

## Type of Change

- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## How Has This Been Tested?

Describe the tests you ran to verify your changes.

## Screenshots (if applicable)

Add screenshots to help explain your changes.

## Checklist

- [ ] My code follows the style guidelines of this project
- [ ] I have performed a self-review of my own code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have made corresponding changes to the documentation
- [ ] My changes generate no new warnings
- [ ] I have tested this on my local environment
```

### Review Process

1. **Automated checks** (if configured): Must pass
2. **Code review**: At least one approval required
3. **Testing**: Maintainer will test your changes
4. **Merge**: If approved, maintainer will merge

### After Your PR is Merged

- Delete your feature branch
- Pull the latest changes from upstream
- Celebrate! 🎉

```bash
git checkout main
git pull upstream main
git branch -d feature/your-feature-name
```

---

## 🧪 Testing Guidelines

### Manual Testing Checklist

- [ ] Application starts without errors
- [ ] Chat interface loads properly
- [ ] Messages send and receive correctly
- [ ] Vector search returns relevant results
- [ ] Error handling works (try invalid inputs)
- [ ] Rate limiting functions properly
- [ ] UI is responsive on mobile

### Adding Tests (Future)

When the test suite is implemented:

```python
# tests/test_vector_store.py
import pytest
from app import query_vector_store

def test_vector_search_returns_results():
    results = query_vector_store("admission requirements", top_k=3)
    assert len(results) == 3
    assert all(r['similarity_score'] > 0 for r in results)

def test_vector_search_handles_empty_query():
    results = query_vector_store("", top_k=3)
    assert results == []
```

---

## 📚 Additional Resources

- [Main README](README.md)
- [API Documentation](docs/API.md)
- [Architecture Guide](docs/ARCHITECTURE.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [GitHub Issues](https://github.com/Tejas-952007/University-Admission-Chatbot/issues)

---

## 🙋 Questions?

If you have questions about contributing:

- Open a [Discussion](https://github.com/Tejas-952007/University-Admission-Chatbot/discussions)
- Ask in an existing [Issue](https://github.com/Tejas-952007/University-Admission-Chatbot/issues)
- Contact the maintainer

---

## 🏆 Recognition

Contributors will be recognized in:

- README.md (Contributors section)
- Release notes
- Project documentation

---

**Thank you for contributing to the University Admission Chatbot! Your efforts help students worldwide get better access to education information.** 🎓
