import os

os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost/test")
os.environ.setdefault("INTEGRATION_MODE", "fake")
os.environ.setdefault("MEDIA_DIR", "/tmp/video-gen-test-media")
