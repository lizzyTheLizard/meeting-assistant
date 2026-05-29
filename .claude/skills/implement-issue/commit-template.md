# Commit Template

```bash
git add <relevant files>
git commit -m "$(cat <<'EOF'
<short imperative message> (#NUMBER)

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
EOF
)"
git push -u origin HEAD
```

## Message rules

- Imperative mood, present tense ("Add", "Fix", "Wire up" — not "Added" or "Adding")
- Subject line under 72 characters
- Issue number in parentheses at the end: `(#NUMBER)`
