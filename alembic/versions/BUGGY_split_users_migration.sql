BEGIN;

-- Step 1: Create new tables
CREATE TABLE "customers" (
  "id" TEXT PRIMARY KEY,
  "email" TEXT UNIQUE NOT NULL,
  "name" TEXT NOT NULL,
  "created_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE "merchants" (
  "id" TEXT PRIMARY KEY,
  "email" TEXT UNIQUE NOT NULL,
  "name" TEXT NOT NULL,
  "business_name" TEXT,
  "created_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Step 2: Update foreign keys in orders table
ALTER TABLE "orders" ADD COLUMN "customer_id" TEXT;
UPDATE "orders" 
SET "customer_id" = "user_id";

-- Step 3: Copy data from User table
INSERT INTO "customers" (id, email, name, created_at)
SELECT id, email, name, created_at
FROM "users"
WHERE "user_type" = 'customer';

INSERT INTO "merchants" (id, email, name, created_at)
SELECT id, email, name, created_at
FROM "users"
WHERE "user_type" = 'merchant';

ALTER TABLE "orders" DROP COLUMN "user_id";

-- Add foreign key constraint
ALTER TABLE "orders" 
  ADD CONSTRAINT "orders_customer_id_fkey" 
  FOREIGN KEY ("customer_id") REFERENCES "customers"(id);

-- Step 4: Drop old table
DROP TABLE "users";

COMMIT;

