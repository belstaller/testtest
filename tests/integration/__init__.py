"""
Integration tests — require a running PostgreSQL instance.

Set TEST_DATABASE_URL before running:
    export TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/anthropic_test_test
    pytest tests/integration -v
"""
