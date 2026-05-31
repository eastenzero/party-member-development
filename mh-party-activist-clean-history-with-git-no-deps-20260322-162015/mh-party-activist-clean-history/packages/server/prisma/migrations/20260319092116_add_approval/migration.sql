-- CreateTable
CREATE TABLE "approval_record" (
    "id" INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    "activist_id" INTEGER NOT NULL,
    "action" TEXT NOT NULL,
    "comment" TEXT,
    "approver" TEXT NOT NULL,
    "created_at" DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT "approval_record_activist_id_fkey" FOREIGN KEY ("activist_id") REFERENCES "party_activist" ("id") ON DELETE CASCADE ON UPDATE CASCADE
);

-- RedefineTables
PRAGMA defer_foreign_keys=ON;
PRAGMA foreign_keys=OFF;
CREATE TABLE "new_party_activist" (
    "id" INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    "serial_no" INTEGER,
    "name" TEXT NOT NULL,
    "gender" TEXT NOT NULL,
    "birth_date" DATETIME NOT NULL,
    "ethnicity" TEXT NOT NULL,
    "native_place" TEXT NOT NULL,
    "major" TEXT NOT NULL,
    "grade" INTEGER NOT NULL,
    "class_no" TEXT NOT NULL,
    "education_level" TEXT NOT NULL,
    "position" TEXT,
    "application_date" DATETIME NOT NULL,
    "activist_date" DATETIME NOT NULL,
    "training_score" INTEGER,
    "age_at_application" INTEGER,
    "months_to_activist" INTEGER,
    "validation_status" TEXT,
    "validation_messages" TEXT,
    "created_at" DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" DATETIME NOT NULL,
    "is_test_data" BOOLEAN NOT NULL DEFAULT false,
    "approval_status" TEXT NOT NULL DEFAULT 'PENDING'
);
INSERT INTO "new_party_activist" ("activist_date", "age_at_application", "application_date", "birth_date", "class_no", "created_at", "education_level", "ethnicity", "gender", "grade", "id", "is_test_data", "major", "months_to_activist", "name", "native_place", "position", "serial_no", "training_score", "updated_at", "validation_messages", "validation_status") SELECT "activist_date", "age_at_application", "application_date", "birth_date", "class_no", "created_at", "education_level", "ethnicity", "gender", "grade", "id", "is_test_data", "major", "months_to_activist", "name", "native_place", "position", "serial_no", "training_score", "updated_at", "validation_messages", "validation_status" FROM "party_activist";
DROP TABLE "party_activist";
ALTER TABLE "new_party_activist" RENAME TO "party_activist";
PRAGMA foreign_keys=ON;
PRAGMA defer_foreign_keys=OFF;
