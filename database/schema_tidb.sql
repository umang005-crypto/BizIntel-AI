-- BizIntel AI: TiDB Cloud schema

-- Fresh installation only.

CREATE DATABASE IF NOT EXISTS bizintel_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

USE bizintel_ai;

CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `email` varchar(320) NOT NULL,
  `full_name` varchar(200) NOT NULL,
  `hashed_password` varchar(255) NOT NULL,
  `role` varchar(30) NOT NULL DEFAULT 'user',
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  `token_version` int NOT NULL DEFAULT '0',
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_users_email` (`email`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `customers` (
  `customer_id` bigint NOT NULL,
  `country` text,
  `signup_date` datetime DEFAULT NULL,
  PRIMARY KEY (`customer_id`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `products` (
  `product_id` bigint NOT NULL,
  `product_name` text,
  `category` text,
  PRIMARY KEY (`product_id`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `orders` (
  `order_id` bigint NOT NULL,
  `customer_id` bigint DEFAULT NULL,
  `order_date` datetime DEFAULT NULL,
  `status` text,
  PRIMARY KEY (`order_id`),
  KEY `fk_orders_customer` (`customer_id`),
  CONSTRAINT `fk_orders_customer` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`customer_id`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `order_items` (
  `item_id` bigint NOT NULL AUTO_INCREMENT,
  `order_id` bigint DEFAULT NULL,
  `product_id` bigint DEFAULT NULL,
  `quantity` bigint DEFAULT NULL,
  `price` bigint DEFAULT NULL,
  PRIMARY KEY (`item_id`),
  KEY `fk_items_order` (`order_id`),
  KEY `fk_items_product` (`product_id`),
  CONSTRAINT `fk_items_order` FOREIGN KEY (`order_id`) REFERENCES `orders` (`order_id`),
  CONSTRAINT `fk_items_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `datasets` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `dataset_name` varchar(200) NOT NULL,
  `original_filename` varchar(255) NOT NULL,
  `table_name` varchar(63) NOT NULL,
  `columns_json` json NOT NULL,
  `row_count` int NOT NULL,
  `file_type` varchar(20) DEFAULT NULL,
  `column_count` int NOT NULL DEFAULT '0',
  `profile_json` json DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `last_queried_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `table_name` (`table_name`),
  KEY `ix_datasets_user_id` (`user_id`),
  CONSTRAINT `datasets_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `password_reset_tokens` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `token_hash` varchar(64) NOT NULL,
  `expires_at` datetime NOT NULL,
  `used_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `request_ip` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_password_reset_tokens_token_hash` (`token_hash`),
  KEY `ix_password_reset_tokens_user_id` (`user_id`),
  KEY `ix_password_reset_tokens_expires_at` (`expires_at`),
  CONSTRAINT `password_reset_tokens_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `query_history` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `dataset_id` int DEFAULT NULL,
  `question` text NOT NULL,
  `generated_sql` text NOT NULL,
  `insight` text NOT NULL,
  `result_columns_json` json DEFAULT NULL,
  `result_json` json DEFAULT NULL,
  `row_count` int NOT NULL DEFAULT '0',
  `quality_json` json DEFAULT NULL,
  `quality_score` float DEFAULT NULL,
  `rag_used` tinyint(1) NOT NULL DEFAULT '0',
  `correction_used` tinyint(1) NOT NULL DEFAULT '0',
  `execution_ms` int DEFAULT NULL,
  `status` varchar(30) NOT NULL DEFAULT 'completed',
  `report_path` varchar(1000) DEFAULT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_query_history_user_id` (`user_id`),
  KEY `ix_query_history_dataset_id` (`dataset_id`),
  CONSTRAINT `query_history_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `query_history_ibfk_2` FOREIGN KEY (`dataset_id`) REFERENCES `datasets` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `analysis_history` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `username` varchar(100) DEFAULT NULL,
  `question` text,
  `sql_query` text,
  `columns_json` json DEFAULT NULL,
  `result_json` json DEFAULT NULL,
  `insight` text,
  `chart_path` text,
  `report_path` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_history_user_time` (`username`,`created_at`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sql_approvals` (
  `approval_id` char(36) NOT NULL,
  `username` varchar(100) NOT NULL,
  `question` text NOT NULL,
  `original_sql` text NOT NULL,
  `proposed_sql` text NOT NULL,
  `approved_sql` text,
  `revision` int NOT NULL DEFAULT '1',
  `status` enum('pending','approved','rejected','executing','executed','failed','expired') NOT NULL DEFAULT 'pending',
  `analyst_feedback` text,
  `rag_used` tinyint(1) NOT NULL DEFAULT '0',
  `rag_sources` json DEFAULT NULL,
  `validation_message` text,
  `execution_error` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `approved_at` timestamp NULL DEFAULT NULL,
  `executed_at` timestamp NULL DEFAULT NULL,
  `expires_at` timestamp NOT NULL,
  PRIMARY KEY (`approval_id`),
  KEY `idx_approval_user_status` (`username`,`status`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `analysis_results` (
  `approval_id` char(36) NOT NULL,
  `revision` int NOT NULL,
  `columns_json` json NOT NULL,
  `result_json` json NOT NULL,
  `analytics_json` json NOT NULL,
  `row_count` int unsigned NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`approval_id`),
  CONSTRAINT `fk_result_approval` FOREIGN KEY (`approval_id`) REFERENCES `sql_approvals` (`approval_id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `analysis_insights` (
  `approval_id` char(36) NOT NULL,
  `ai_insight` mediumtext NOT NULL,
  `ai_generated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`approval_id`),
  FOREIGN KEY (`approval_id`)
    REFERENCES `analysis_results` (`approval_id`)
    ON DELETE RESTRICT

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `verified_feedback` (
  `feedback_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `approval_id` char(36) NOT NULL,
  `verified_by` varchar(100) NOT NULL,
  `analyst_explanation` text NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`feedback_id`),
  UNIQUE KEY `uq_feedback_approval` (`approval_id`),
  KEY `idx_feedback_user` (`verified_by`),
  CONSTRAINT `fk_feedback_result` FOREIGN KEY (`approval_id`) REFERENCES `analysis_results` (`approval_id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `feedback_metadata` (
  `feedback_id` bigint unsigned NOT NULL,
  `embedding_json` json DEFAULT NULL,
  `embedding_model` varchar(100) DEFAULT NULL,
  `status` enum('verified','revoked') NOT NULL DEFAULT 'verified',
  `revoked_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`feedback_id`),
  FOREIGN KEY (`feedback_id`)
    REFERENCES `verified_feedback` (`feedback_id`)
    ON DELETE RESTRICT

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
