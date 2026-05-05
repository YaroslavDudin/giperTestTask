CREATE TABLE IF NOT EXISTS тест (
    "номер договора" TEXT,
    "дата" TIMESTAMP,
    "название листа" TEXT,
    "inserted_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_test_date ON тест (DATE("дата"));
