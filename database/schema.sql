-- Smart Medicine Identification
-- Database Schema for MySQL 8.0+ / MariaDB
-- Character set: utf8mb4, Collation: utf8mb4_unicode_ci

CREATE DATABASE IF NOT EXISTS `smart_medicine`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE `smart_medicine`;

SET FOREIGN_KEY_CHECKS = 0;

-- 1. Manufacturers Table
DROP TABLE IF EXISTS `manufacturers`;
CREATE TABLE `manufacturers` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(150) NOT NULL UNIQUE,
  `address` TEXT NULL,
  `contact_phone` VARCHAR(50) NULL,
  `email` VARCHAR(120) NULL,
  `website` VARCHAR(255) NULL,
  `country` VARCHAR(80) NOT NULL DEFAULT 'India',
  `description` TEXT NULL,
  `is_verified` TINYINT(1) NOT NULL DEFAULT 1,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX `idx_mfg_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Medicine Categories Table
DROP TABLE IF EXISTS `medicine_categories`;
CREATE TABLE `medicine_categories` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name_en` VARCHAR(100) NOT NULL UNIQUE,
  `name_ta` VARCHAR(150) NULL,
  `name_hi` VARCHAR(150) NULL,
  `icon` VARCHAR(60) NOT NULL DEFAULT 'bi-capsule',
  `description` TEXT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Medicines Table
DROP TABLE IF EXISTS `medicines`;
CREATE TABLE `medicines` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `brand_name` VARCHAR(200) NOT NULL,
  `generic_name` VARCHAR(250) NOT NULL,
  `manufacturer_id` INT NULL,
  `category_id` INT NULL,
  `dosage_form` VARCHAR(80) NOT NULL DEFAULT 'Tablet', -- Tablet, Capsule, Syrup, Injection, Ointment
  `strength` VARCHAR(80) NOT NULL DEFAULT '', -- e.g. 500mg, 10mg/5ml
  `barcode` VARCHAR(64) NULL,
  `image_url` VARCHAR(500) NULL,
  
  -- Multilingual Content: English
  `uses_en` TEXT NOT NULL,
  `side_effects_en` TEXT NOT NULL,
  `warnings_en` TEXT NOT NULL,
  `precautions_en` TEXT NULL,
  `dosage_info_en` TEXT NULL,
  `storage_en` TEXT NOT NULL,
  
  -- Multilingual Content: Tamil (தமிழ்)
  `name_ta` VARCHAR(200) NULL,
  `uses_ta` TEXT NULL,
  `side_effects_ta` TEXT NULL,
  `warnings_ta` TEXT NULL,
  `precautions_ta` TEXT NULL,
  `dosage_info_ta` TEXT NULL,
  `storage_ta` TEXT NULL,
  `is_ta_verified` TINYINT(1) NOT NULL DEFAULT 0,

  -- Multilingual Content: Hindi (हिन्दी)
  `name_hi` VARCHAR(200) NULL,
  `uses_hi` TEXT NULL,
  `side_effects_hi` TEXT NULL,
  `warnings_hi` TEXT NULL,
  `precautions_hi` TEXT NULL,
  `dosage_info_hi` TEXT NULL,
  `storage_hi` TEXT NULL,
  `is_hi_verified` TINYINT(1) NOT NULL DEFAULT 0,
  
  -- Verification & Publishing State
  `is_verified` TINYINT(1) NOT NULL DEFAULT 1,
  `is_published` TINYINT(1) NOT NULL DEFAULT 1,
  `source_note` VARCHAR(255) NULL DEFAULT 'Indian Pharmacopoeia & Drug Formulary',
  `source_name` VARCHAR(150) NULL DEFAULT 'Indian Pharmacopoeia & Drug Formulary',
  `source_url` VARCHAR(500) NULL,
  `retrieval_date` DATETIME NULL,
  `verification_status` VARCHAR(80) NOT NULL DEFAULT 'Verified',
  `is_online_fetched` TINYINT(1) NOT NULL DEFAULT 0,
  `views_count` INT NOT NULL DEFAULT 0,
  
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  
  CONSTRAINT `fk_med_mfg` FOREIGN KEY (`manufacturer_id`) REFERENCES `manufacturers` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_med_cat` FOREIGN KEY (`category_id`) REFERENCES `medicine_categories` (`id`) ON DELETE SET NULL,
  
  INDEX `idx_med_name` (`name`),
  INDEX `idx_med_brand` (`brand_name`),
  INDEX `idx_med_generic` (`generic_name`),
  INDEX `idx_med_barcode` (`barcode`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Medicine Batches (Optional expiry tracking module)
DROP TABLE IF EXISTS `medicine_batches`;
CREATE TABLE `medicine_batches` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `medicine_id` INT NOT NULL,
  `batch_number` VARCHAR(60) NOT NULL,
  `manufacturing_date` DATE NOT NULL,
  `expiry_date` DATE NOT NULL,
  `quantity` INT NOT NULL DEFAULT 0,
  `status` VARCHAR(30) NOT NULL DEFAULT 'Active', -- Active, Expired, Near Expiry
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT `fk_batch_med` FOREIGN KEY (`medicine_id`) REFERENCES `medicines` (`id`) ON DELETE CASCADE,
  INDEX `idx_batch_num` (`batch_number`),
  INDEX `idx_batch_exp` (`expiry_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Search History Table (Anonymous / Local Storage compatible)
DROP TABLE IF EXISTS `search_history`;
CREATE TABLE `search_history` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `query` VARCHAR(200) NOT NULL,
  `search_type` VARCHAR(50) NOT NULL DEFAULT 'text',
  `results_count` INT NOT NULL DEFAULT 0,
  `ip_address` VARCHAR(45) NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX `idx_search_query` (`query`),
  INDEX `idx_search_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Scan History Table
DROP TABLE IF EXISTS `scan_history`;
CREATE TABLE `scan_history` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `scan_type` VARCHAR(30) NOT NULL, -- 'photo' or 'barcode'
  `scanned_value` VARCHAR(255) NULL,
  `detected_text` TEXT NULL,
  `matched_medicine_id` INT NULL,
  `image_path` VARCHAR(255) NULL,
  `status` VARCHAR(40) NOT NULL DEFAULT 'success', -- 'success', 'not_found', 'unclear'
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT `fk_scan_med` FOREIGN KEY (`matched_medicine_id`) REFERENCES `medicines` (`id`) ON DELETE SET NULL,
  INDEX `idx_scan_type` (`scan_type`),
  INDEX `idx_scan_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Notifications Table
DROP TABLE IF EXISTS `notifications`;
CREATE TABLE `notifications` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `title` VARCHAR(150) NOT NULL,
  `message` TEXT NOT NULL,
  `notification_type` VARCHAR(40) NOT NULL DEFAULT 'info', -- info, warning, alert
  `is_read` TINYINT(1) NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Online Search Cache Table (Reduces repeated external requests)
DROP TABLE IF EXISTS `online_search_cache`;
CREATE TABLE `online_search_cache` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `query_key` VARCHAR(200) NOT NULL,
  `result_json` MEDIUMTEXT NULL,
  `status` VARCHAR(50) NOT NULL DEFAULT 'found', -- 'found', 'not_found', 'error'
  `source_name` VARCHAR(150) NULL,
  `source_url` VARCHAR(500) NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `expires_at` DATETIME NOT NULL,
  INDEX `idx_cache_query` (`query_key`),
  INDEX `idx_cache_expires` (`expires_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;
