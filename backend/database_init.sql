-- ============================================================
-- 密码学规约与可组合安全证明辅助工具 - 数据库初始化脚本
-- 适用于 MySQL 5.7+ / 8.0+
-- 使用方式: mysql -u root -p < database_init.sql
-- ============================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ------------------------------------------------------------
-- 1. 创建数据库
-- ------------------------------------------------------------
DROP DATABASE IF EXISTS `cryptool`;
CREATE DATABASE `cryptool` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `cryptool`;

-- ============================================================
-- 2. Django 基础表（框架必需）
-- ============================================================

CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_uniq` (`app_label`,`model`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `django_content_type` (`id`,`app_label`,`model`) VALUES
(1,'admin','logentry'),
(2,'auth','permission'),
(3,'auth','group'),
(4,'contenttypes','contenttype'),
(5,'sessions','session'),
(6,'users','user'),
(7,'users','developerapplication'),
(9,'cases','favorite'),
(10,'cases','proofcase'),
(11,'prompts','prompttemplate'),
(12,'prompts','templateevaluation'),
(13,'proofs','proofgeneration'),
(14,'proofs','proofvalidation'),
(17,'notes','note'),
(18,'system','auditlog'),
(20,'datasets','cryptodataset'),
(21,'datasets','datasetitem'),
(22,'datasets','trainingjob');

CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_codename_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `fk_authperm_ct` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_auth_group_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_uniq` (`group_id`,`permission_id`),
  CONSTRAINT `fk_agp_group` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `fk_agp_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `idx_session_expire` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 3. 用户模块 (users)
-- ============================================================

CREATE TABLE `users` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL DEFAULT 0,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL DEFAULT '',
  `last_name` varchar(150) NOT NULL DEFAULT '',
  `is_staff` tinyint(1) NOT NULL DEFAULT 0,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `date_joined` datetime(6) NOT NULL,
  `email` varchar(191) NOT NULL,
  `role` varchar(20) NOT NULL DEFAULT 'user' COMMENT 'user|developer|admin',
  `avatar` varchar(100) DEFAULT NULL,
  `phone` varchar(20) NOT NULL DEFAULT '',
  `bio` longtext NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'active' COMMENT 'active|disabled',
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

CREATE TABLE `users_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `users_groups_uniq` (`user_id`,`group_id`),
  CONSTRAINT `fk_ug_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `fk_ug_group` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `users_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `users_user_permissions_uniq` (`user_id`,`permission_id`),
  CONSTRAINT `fk_uup_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `fk_uup_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `fk_dal_ct` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `fk_dal_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `developer_applications` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `qualification` longtext NOT NULL COMMENT '开发资质描述',
  `attachment` varchar(100) DEFAULT NULL COMMENT '资质附件',
  `status` varchar(20) NOT NULL DEFAULT 'pending' COMMENT 'pending|approved|rejected',
  `review_comment` longtext NOT NULL,
  `reviewed_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `reviewed_by_id` bigint(20) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_devapp_reviewer` (`reviewed_by_id`),
  KEY `idx_devapp_user` (`user_id`),
  CONSTRAINT `fk_devapp_reviewer` FOREIGN KEY (`reviewed_by_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_devapp_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='开发者申请表';

-- ============================================================
-- 4. 案例模块 (cases)
-- ============================================================

CREATE TABLE `proof_cases` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL COMMENT '标题',
  `description` longtext NOT NULL COMMENT '描述',
  `content` longtext NOT NULL COMMENT '证明内容',
  `proof_type` varchar(20) NOT NULL COMMENT 'reduction|composable',
  `background` longtext NOT NULL COMMENT '证明背景',
  `logic_framework` longtext NOT NULL COMMENT '逻辑框架',
  `applicable_scenario` longtext NOT NULL COMMENT '适用场景',
  `key_points` longtext NOT NULL COMMENT '逻辑要点',
  `cover_image` varchar(100) DEFAULT NULL COMMENT '封面图片',
  `status` varchar(20) NOT NULL DEFAULT 'draft' COMMENT 'draft|pending|approved|rejected',
  `view_count` int(11) NOT NULL DEFAULT 0,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `author_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_case_author` (`author_id`),
  CONSTRAINT `fk_case_author` FOREIGN KEY (`author_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='证明案例表';

CREATE TABLE `favorites` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `target_type` varchar(20) NOT NULL COMMENT 'case|template',
  `target_id` int(11) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `favorites_uniq` (`user_id`,`target_type`,`target_id`),
  CONSTRAINT `fk_fav_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='收藏表';


-- ============================================================
-- 5. 模板模块 (prompts)
-- ============================================================

CREATE TABLE `prompt_templates` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL COMMENT '模板名称',
  `description` longtext NOT NULL COMMENT '模板描述',
  `content` longtext NOT NULL COMMENT '模板内容',
  `proof_type` varchar(20) NOT NULL COMMENT 'reduction|composable|general',
  `category` varchar(50) NOT NULL DEFAULT '' COMMENT '分类',
  `status` varchar(20) NOT NULL DEFAULT 'draft' COMMENT 'draft|pending|approved|rejected',
  `usage_count` int(11) NOT NULL DEFAULT 0,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `author_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_template_author` (`author_id`),
  CONSTRAINT `fk_template_author` FOREIGN KEY (`author_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='提示词模板表';

CREATE TABLE `template_evaluations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `score` int(11) NOT NULL DEFAULT 0 COMMENT '评分',
  `accuracy_rate` double NOT NULL DEFAULT 0 COMMENT '准确率',
  `comment` longtext NOT NULL COMMENT '评估意见',
  `created_at` datetime(6) NOT NULL,
  `evaluator_id` bigint(20) NOT NULL,
  `template_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_eval_evaluator` (`evaluator_id`),
  KEY `idx_eval_template` (`template_id`),
  CONSTRAINT `fk_eval_evaluator` FOREIGN KEY (`evaluator_id`) REFERENCES `users` (`id`),
  CONSTRAINT `fk_eval_template` FOREIGN KEY (`template_id`) REFERENCES `prompt_templates` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模板评估表';

-- ============================================================
-- 6. 证明模块 (proofs)
-- ============================================================

CREATE TABLE `proof_generations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `input_text` longtext NOT NULL COMMENT '输入文本',
  `output_text` longtext NOT NULL COMMENT '输出文本',
  `status` varchar(20) NOT NULL DEFAULT 'processing' COMMENT 'processing|completed|failed',
  `model_name` varchar(100) NOT NULL DEFAULT 'deepseek-chat' COMMENT '模型名称',
  `token_count` int(11) NOT NULL DEFAULT 0,
  `created_at` datetime(6) NOT NULL,
  `prompt_template_id` bigint(20) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_gen_template` (`prompt_template_id`),
  KEY `idx_gen_user` (`user_id`),
  CONSTRAINT `fk_gen_template` FOREIGN KEY (`prompt_template_id`) REFERENCES `prompt_templates` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_gen_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='证明生成记录表';

CREATE TABLE `proof_validations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `input_proof` longtext NOT NULL COMMENT '输入的证明步骤',
  `issues_found` longtext NOT NULL COMMENT '发现的问题',
  `suggestions` longtext NOT NULL COMMENT '改进建议',
  `result` varchar(20) NOT NULL DEFAULT 'pass' COMMENT 'pass|has_issues|failed',
  `created_at` datetime(6) NOT NULL,
  `proof_generation_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_val_gen` (`proof_generation_id`),
  KEY `idx_val_user` (`user_id`),
  CONSTRAINT `fk_val_gen` FOREIGN KEY (`proof_generation_id`) REFERENCES `proof_generations` (`id`),
  CONSTRAINT `fk_val_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='证明校验记录表';

-- ============================================================
-- 7. 数据集与训练模块 (datasets)
-- ============================================================

CREATE TABLE `crypto_datasets` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL COMMENT '数据集名称',
  `description` longtext NOT NULL COMMENT '描述',
  `source` varchar(20) NOT NULL DEFAULT 'manual' COMMENT 'manual|import|crawl|system',
  `source_url` varchar(200) NOT NULL DEFAULT '',
  `item_count` int(11) NOT NULL DEFAULT 0,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `creator_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_dataset_creator` (`creator_id`),
  CONSTRAINT `fk_dataset_creator` FOREIGN KEY (`creator_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='密码学数据集表';

CREATE TABLE `dataset_items` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `title` varchar(300) NOT NULL DEFAULT '' COMMENT '标题',
  `category` varchar(30) NOT NULL DEFAULT 'other' COMMENT '类别',
  `instruction` longtext NOT NULL COMMENT '指令/问题',
  `input_context` longtext NOT NULL COMMENT '输入上下文',
  `output` longtext NOT NULL COMMENT '期望输出',
  `source_paper` varchar(500) NOT NULL DEFAULT '' COMMENT '来源论文',
  `difficulty` int(11) NOT NULL DEFAULT 3 COMMENT '难度1-5',
  `quality_score` double NOT NULL DEFAULT 0 COMMENT '质量分数',
  `is_validated` tinyint(1) NOT NULL DEFAULT 0 COMMENT '是否已验证',
  `created_at` datetime(6) NOT NULL,
  `dataset_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_item_dataset` (`dataset_id`),
  CONSTRAINT `fk_item_dataset` FOREIGN KEY (`dataset_id`) REFERENCES `crypto_datasets` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='数据集样本表';

CREATE TABLE `training_jobs` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL COMMENT '任务名称',
  `model_type` varchar(20) NOT NULL DEFAULT 'embedding' COMMENT 'embedding|lora',
  `base_model` varchar(200) NOT NULL DEFAULT 'paraphrase-multilingual-MiniLM-L12-v2',
  `status` varchar(20) NOT NULL DEFAULT 'pending' COMMENT 'pending|preparing|training|completed|failed',
  `epochs` int(11) NOT NULL DEFAULT 3,
  `batch_size` int(11) NOT NULL DEFAULT 16,
  `learning_rate` double NOT NULL DEFAULT 2e-5,
  `train_samples` int(11) NOT NULL DEFAULT 0,
  `current_epoch` int(11) NOT NULL DEFAULT 0,
  `train_loss` double NOT NULL DEFAULT 0,
  `eval_score` double NOT NULL DEFAULT 0,
  `output_dir` varchar(500) NOT NULL DEFAULT '',
  `error_message` longtext NOT NULL,
  `started_at` datetime(6) DEFAULT NULL,
  `finished_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `dataset_id` bigint(20) NOT NULL,
  `creator_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_job_dataset` (`dataset_id`),
  KEY `idx_job_creator` (`creator_id`),
  CONSTRAINT `fk_job_dataset` FOREIGN KEY (`dataset_id`) REFERENCES `crypto_datasets` (`id`),
  CONSTRAINT `fk_job_creator` FOREIGN KEY (`creator_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型训练任务表';

-- ============================================================
-- 8. 笔记模块 (notes)
-- ============================================================

CREATE TABLE `notes` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `content` longtext NOT NULL COMMENT '笔记内容',
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `case_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_note_case` (`case_id`),
  KEY `idx_note_user` (`user_id`),
  CONSTRAINT `fk_note_case` FOREIGN KEY (`case_id`) REFERENCES `proof_cases` (`id`),
  CONSTRAINT `fk_note_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='学习笔记表';

-- ============================================================
-- 9. 系统模块 (system)
-- ============================================================


CREATE TABLE `audit_logs` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `action` varchar(100) NOT NULL COMMENT '操作',
  `target_type` varchar(50) NOT NULL COMMENT '目标类型',
  `target_id` int(11) DEFAULT NULL,
  `detail` longtext NOT NULL COMMENT '详情',
  `ip_address` varchar(50) NOT NULL DEFAULT '',
  `created_at` datetime(6) NOT NULL,
  `operator_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_log_operator` (`operator_id`),
  CONSTRAINT `fk_log_operator` FOREIGN KEY (`operator_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='审计日志表';

-- ============================================================
-- 10. 种子数据
-- ============================================================

-- 10.1 用户数据（密码均为: password123）
INSERT INTO `users` VALUES (1,'pbkdf2_sha256$600000$yR9qwxJhyXJbKh0z4QqbQ5$UeS1R3KngKzRw0Qy7J6hlfhrlnwC57OJkfWBoi4vzoA=',NULL,1,'admin','','',1,1,'2026-03-17 01:47:13.589187','admin@cryptool.com','admin','','','系统管理员','active','2026-03-17 01:47:13.589684','2026-03-17 01:47:13.589684'),(2,'pbkdf2_sha256$600000$k7Kk379mBl3p1hp2euHAHC$IS1/6R1NoSsytvcOmCtZuHK7ofnWIbWh/F60Ld35s7g=',NULL,0,'developer1','','',0,1,'2026-03-17 01:47:13.688576','dev1@cryptool.com','developer','','','密码学协议形式化验证研究员，专注于UC框架下的可组合安全证明','active','2026-03-17 01:47:13.688576','2026-03-17 01:47:13.688576'),(3,'pbkdf2_sha256$600000$BwoNu9NSD45K9nuXJRHZaf$oXS8Jg9R8/U9z6atP4megd9JB5CvnwBTUYzlB0dp7hA=',NULL,0,'developer2','','',0,1,'2026-03-17 01:47:13.789522','dev2@cryptool.com','developer','','','信息安全博士，研究方向为密码学规约证明与零知识证明','active','2026-03-17 01:47:13.789522','2026-03-17 01:47:13.789522'),(4,'pbkdf2_sha256$600000$e2gXJyU3lXC4s5B31KxxlN$OKf8YuG6rfUHxh5O+Tl2FJYDK8WOQb2Oi54Xf4JxNwc=',NULL,0,'zhangsan','','',0,1,'2026-03-17 01:47:13.897653','zhangsan@example.com','user','','','密码学研究生，研究方向为公钥密码体制安全性分析','active','2026-03-17 01:47:13.898109','2026-03-17 01:47:13.898109'),(5,'pbkdf2_sha256$600000$P56Sg4grhYocku1yW3NcZb$TkqB6hSed7jRFvsGbdeSjvfbZvLqw6B5hdc1tQ3UHaI=',NULL,0,'lisi','','',0,1,'2026-03-17 01:47:14.000910','lisi@example.com','user','','','信息安全专业本科生，对密码学证明方法论感兴趣','active','2026-03-17 01:47:14.000910','2026-03-17 01:47:14.000910'),(6,'pbkdf2_sha256$600000$5W3khST3nF2oylemLPMYFQ$N/keozP096NyV14QWqRYWDtP+xepgGzjydqope5z1xY=',NULL,0,'wangwu','','',0,1,'2026-03-17 01:47:14.108841','wangwu@example.com','user','','','网络安全工程师，学习密码学形式化方法','active','2026-03-17 01:47:14.109343','2026-03-17 01:47:14.109343'),(7,'pbkdf2_sha256$600000$8sQ0nwSYB0DQiX96FcrgM0$sUgiS/IcxORUdpl9KzDCpfjPxbOuhmh12blUlRkIgC0=',NULL,0,'zhaoliu','','',0,1,'2026-03-17 01:47:14.217273','zhaoliu@example.com','user','','','数学系研究生，研究代数结构在密码学中的应用','active','2026-03-17 01:47:14.217273','2026-03-17 01:47:14.217273'),(8,'pbkdf2_sha256$600000$l8Qp8dS2OT6fE15qVEkbI6$1jqH1iIG1jY9zMV66g/4cb5gPvvdQA4GMI10ngtCeXg=',NULL,0,'sunqi','','',0,1,'2026-03-17 01:47:14.306175','sunqi@example.com','user','','','密码学爱好者，自学可组合安全理论','active','2026-03-17 01:47:14.306671','2026-03-17 01:47:14.306671');

-- 10.2 证明案例
INSERT INTO `proof_cases` VALUES (1,'RSA加密方案的IND-CPA安全性规约证明','本案例展示了如何通过规约证明方法，将RSA加密方案的IND-CPA安全性归约到RSA困难问题。','定理：如果RSA问题是困难的，则RSA-OAEP加密方案满足IND-CPA安全性。\n\n证明思路：\n1. 假设存在一个PPT敌手A能以不可忽略的优势攻破RSA-OAEP的IND-CPA安全性\n2. 构造一个规约算法B，利用敌手A来解决RSA问题\n3. 规约算法B的构造：\n   - B接收RSA挑战(N, e, y)，其中y = x^e mod N\n   - B模拟IND-CPA安全实验给敌手A\n   - B使用随机预言机编程技术处理Hash查询\n   - 当A输出猜测bit b\'时，B从A的查询记录中提取x的信息\n4. 分析B的成功概率：Pr[B成功] >= Pr[A成功] - negl(n)\n5. 若A的优势不可忽略，则B解决RSA问题的概率也不可忽略，矛盾\n\n关键逻辑节点：\n- 模拟的不可区分性：B模拟的实验与真实实验统计不可区分\n- 随机预言机假设下的编程自由度\n- 概率分析的严格性','reduction','RSA加密是最经典的公钥加密方案之一。IND-CPA安全性要求敌手在选择明文攻击下无法区分两个消息的密文。','规约证明框架：假设安全定义被打破 -> 构造规约算法 -> 利用攻击者解决困难问题 -> 矛盾','适用于基于困难问题假设的公钥加密方案安全性证明','规约算法的构造是核心，需要确保模拟的完美性和概率分析的准确性','','approved',156,'2026-03-17 01:47:14.308161','2026-03-17 01:47:14.308161',2),(2,'Diffie-Hellman密钥交换的UC安全性证明','在UC框架下证明Diffie-Hellman密钥交换协议的可组合安全性，展示理想函数与真实协议的不可区分性。','定理：在DDH假设下，Diffie-Hellman密钥交换协议UC-实现了理想密钥交换功能F_KE。\n\n证明框架：\n1. 定义理想功能F_KE：\n   - F_KE接收双方的会话请求\n   - 随机选择密钥k并分发给双方\n   - 通知模拟器交换发生（不泄露密钥）\n\n2. 构造模拟器S：\n   - S在环境Z看来，模拟真实协议的执行\n   - S不知道真实密钥，使用随机值替代\n   - S处理腐败参与方的情况\n\n3. 不可区分性证明（混合论证）：\n   Game 0: 真实世界执行\n   Game 1: 用g^{ab}替换为随机值（DDH假设）\n   Game 2: 理想世界执行\n   \n   |Pr[Z输出1 in Game 0] - Pr[Z输出1 in Game 2]| <= Adv_DDH + negl(n)\n\n4. 结论：真实世界与理想世界在计算上不可区分','composable','UC（通用可组合性）框架是Canetti在2001年提出的安全分析框架，允许协议在任意组合下保持安全性。','UC证明框架：定义理想功能 -> 构造模拟器 -> 混合论证证明不可区分性','适用于需要在组合环境下保证安全性的密钥交换协议','模拟器构造需处理所有腐败场景，混合论证需严格关联DDH假设','','approved',203,'2026-03-17 01:47:14.309169','2026-03-17 01:47:14.309169',2),(3,'ElGamal加密方案的语义安全性规约证明','通过将ElGamal加密的语义安全性规约到DDH（判定Diffie-Hellman）问题的困难性。','定理：在DDH假设下，ElGamal加密方案是语义安全的（IND-CPA）。\n\n证明：\n1. ElGamal方案回顾：\n   - 密钥生成：选择群G，生成元g，随机选x，公钥pk=(G,g,h=g^x)，私钥sk=x\n   - 加密：Enc(pk,m) = (g^r, h^r * m)，r随机\n   - 解密：Dec(sk,(c1,c2)) = c2 / c1^x\n\n2. 规约构造：\n   给定DDH挑战(g, g^a, g^b, T)，构造B模拟IND-CPA实验：\n   - B设置pk = (G, g, h=g^a)\n   - 敌手A提交m0, m1\n   - B随机选b，计算密文(g^b, T * m_b)\n   - 若T = g^{ab}（DDH元组），则密文是合法的\n   - 若T是随机的，则密文与消息统计独立\n\n3. 分析：\n   Adv_CPA(A) = |Pr[A猜对|DDH] - Pr[A猜对|随机]| <= Adv_DDH(B)\n\n4. DDH困难 => ElGamal IND-CPA安全','reduction','ElGamal加密方案是基于离散对数问题的公钥加密方案，由Taher ElGamal在1985年提出。','规约证明：DDH挑战嵌入到加密方案的安全实验中','适用于基于DDH假设的加密方案安全性分析','DDH元组与随机元组的切换是规约的关键步骤','','approved',178,'2026-03-17 01:47:14.309667','2026-03-17 01:47:14.309667',3),(4,'安全多方计算协议的UC可组合安全证明','基于秘密共享的安全多方计算协议在UC框架下的可组合安全证明，涵盖半诚实模型和恶意模型。','定理：基于Shamir秘密共享的BGW协议在诚实多数假设下，UC-实现了安全多方计算理想功能F_MPC。\n\n证明概要：\n\n1. 理想功能F_MPC定义：\n   - 接收各方输入(x1,...,xn)\n   - 计算f(x1,...,xn) = (y1,...,yn)\n   - 将yi分发给参与方Pi\n   - 腐败方输入可由模拟器替换\n\n2. 协议描述（BGW协议）：\n   - 输入共享阶段：各方使用(t,n)-Shamir秘密共享分享输入\n   - 计算阶段：使用同态性质在份额上直接计算加法和乘法\n   - 输出重构阶段：各方交换份额重构输出\n\n3. 模拟器S的构造（半诚实模型，腐败方集合C，|C|<n/2）：\n   - S从F_MPC获得腐败方的输出{yi}_{i in C}\n   - S为每个门模拟腐败方看到的份额视图\n   - 使用份额的随机性来保证模拟视图的一致性\n   \n4. 不可区分性论证：\n   利用Shamir秘密共享的信息论安全性：\n   任意t个份额与随机值不可区分\n   => 模拟器S的输出与真实协议中腐败方的视图完美不可区分\n\n5. 从半诚实到恶意模型：\n   添加零知识证明确保各方行为正确\n   GMW编译器技术','composable','安全多方计算允许多个不互信的参与方共同计算一个函数，同时保护各自的输入隐私。','UC框架：理想功能定义 -> 模拟器构造 -> 信息论/计算不可区分性','适用于需要在组合环境下保证隐私安全的多方计算协议','信息论安全的秘密共享是模拟器构造的基础，诚实多数假设是必要条件','','approved',245,'2026-03-17 01:47:14.310846','2026-03-17 01:47:14.310846',2),(5,'数字签名方案的EUF-CMA安全性规约证明','以Schnorr签名方案为例，展示如何将签名方案的存在不可伪造性（EUF-CMA）规约到离散对数问题。','定理：在随机预言机模型下，如果离散对数问题是困难的，则Schnorr签名方案是EUF-CMA安全的。\n\n证明（Forking Lemma技术）：\n\n1. Schnorr签名方案：\n   - 密钥生成：私钥x，公钥y=g^x\n   - 签名：选随机k，R=g^k，e=H(m||R)，s=k-xe mod q\n   - 验证：检查g^s * y^e = R\n\n2. 规约构造（使用Forking Lemma）：\n   给定离散对数挑战y=g^x，构造B如下：\n   \n   a) B将y设为公钥，模拟签名预言机和Hash预言机\n   b) 对Hash查询H(m||R)：编程返回随机值e，记录(m,R,e)\n   c) 对签名查询Sign(m)：选随机s,e，设R=g^s*y^e，编程H(m||R)=e\n   d) 当A输出伪造(m*,sigma*)：\n      - 回溯（rewinding）A到同一随机带\n      - 给H(m*||R*)不同的响应e\'\n      - 获得两个有效签名(e,s)和(e\',s\')\n      - 计算x = (s-s\')/(e\'-e) mod q\n\n3. 成功概率分析（Forking Lemma）：\n   若A的伪造成功概率为eps，则B解决DL的概率 >= eps^2/(2*q_H) - negl(n)\n   其中q_H是Hash查询次数','reduction','EUF-CMA安全性是数字签名最标准的安全定义，要求敌手在自适应选择消息攻击下无法伪造新消息的签名。','规约证明 + Forking Lemma：利用回溯技术从两次执行中提取离散对数','适用于基于离散对数问题的签名方案安全性证明','Forking Lemma的正确应用和概率损失分析','','approved',192,'2026-03-17 01:47:14.311344','2026-03-17 01:47:14.311344',3),(6,'不经意传输协议的UC安全证明','1-out-of-2不经意传输（OT）协议在UC框架下的可组合安全证明。','定理：基于DDH假设的Peikert-Vaikuntanathan-Waters OT协议UC-实现了1-out-of-2 OT理想功能F_OT。\n\n证明大纲：\n\n1. 理想功能F_OT：\n   - 发送方输入(m0, m1)\n   - 接收方输入选择比特b\n   - F_OT将m_b发送给接收方\n   - 发送方不知道b，接收方不知道m_{1-b}\n\n2. 协议步骤：\n   - 公共参考串(CRS)：生成元g和随机元素h\n   - 接收方：选择r，计算pk_b = g^r, pk_{1-b} = h/pk_b\n   - 发送方：用pk_0加密m0，用pk_1加密m1\n   - 接收方：用sk=r解密m_b\n\n3. 模拟器构造（两种腐败场景）：\n   \n   场景A：腐败发送方\n   - S获取发送方的(m0,m1)\n   - S将(m0,m1)发送给F_OT\n   - S模拟协议执行（CRS编程使得两个pk都可解密）\n   \n   场景B：腐败接收方\n   - S获取接收方的选择比特b\n   - S从F_OT获得m_b\n   - S模拟CRS使得pk_{1-b}对应的密文不可解密\n\n4. 安全性归约到DDH假设：\n   CRS中(g, h, pk_0, pk_1)的分布在DDH假设下不可区分','composable','不经意传输是安全多方计算的基本构建模块，在UC框架下证明OT的安全性对于构建更复杂的安全协议至关重要。','UC框架 + CRS模型：利用公共参考串实现模拟器的编程自由度','适用于需要可组合安全性的不经意传输协议及其上层应用','双向模拟（腐败发送方和腐败接收方）的完备性是UC证明的核心挑战','','approved',167,'2026-03-17 01:47:14.311841','2026-03-17 01:47:14.311841',2),(7,'零知识证明系统的可靠性与零知识性规约证明','以Sigma协议为例，证明其具有特殊可靠性和诚实验证者零知识性。','定理：Schnorr识别协议是一个具有特殊可靠性和诚实验证者零知识性的Sigma协议。\n\n证明：\n\nPart 1 - 特殊可靠性：\n给定公钥y=g^x和两个接受转录(a,e,z)和(a,e\',z\')，其中e!=e\'：\n- 由验证等式：g^z = a * y^e 和 g^{z\'} = a * y^{e\'}\n- 相除得：g^{z-z\'} = y^{e-e\'}\n- 因此：x = (z-z\')/(e-e\') mod q\n- 结论：从两个不同挑战的有效转录可以提取证据x\n\nPart 2 - 诚实验证者零知识性（HVZK）：\n构造模拟器M(y)：\n- 随机选择e, z\n- 计算a = g^z * y^{-e}\n- 输出转录(a, e, z)\n\n验证模拟分布与真实分布的等价性：\n- 真实分布：k随机，a=g^k, e随机, z=k+xe mod q\n- 模拟分布：z随机，e随机, a=g^z*y^{-e}\n- 两者中(a,e,z)的联合分布完全相同（统计距离为0）\n\nPart 3 - 从HVZK到全零知识（Fiat-Shamir变换后）：\n在随机预言机模型下，通过编程H实现非交互零知识','reduction','零知识证明允许证明者在不泄露任何额外信息的情况下，向验证者证明某个陈述的正确性。','分别证明可靠性（提取器构造）和零知识性（模拟器构造）','适用于基于离散对数的Sigma协议及其变体','特殊可靠性的代数提取和HVZK模拟器的分布等价性','','approved',134,'2026-03-17 01:47:14.313357','2026-03-17 01:47:14.313357',3),(8,'承诺方案的绑定性与隐藏性证明','基于离散对数的Pedersen承诺方案的完美隐藏性和计算绑定性证明。','定理：Pedersen承诺方案满足完美隐藏性和计算绑定性（在离散对数假设下）。\n\nPedersen承诺方案：\n- 公共参数：群G，阶q，生成元g, h（其中h的离散对数未知）\n- 承诺：C(m,r) = g^m * h^r，其中r随机\n- 打开：揭示(m, r)，验证C = g^m * h^r\n\n完美隐藏性证明：\n对任意消息m，承诺值C = g^m * h^r\n由于r在Z_q上均匀随机，h^r在群G上均匀分布\n=> C在G上均匀分布，与m完全无关\n=> 信息论级别的隐藏性（完美隐藏）\n\n计算绑定性证明（规约到离散对数）：\n假设敌手A能找到(m,r)和(m\',r\')使得：\ng^m * h^r = g^{m\'} * h^{r\'}，其中m != m\'\n=> g^{m-m\'} = h^{r\'-r}\n=> 若r != r\'，则 log_g(h) = (m-m\')/(r\'-r) mod q\n=> 构造规约B：给定(g,h)，运行A，若A成功打破绑定性，B输出离散对数\n=> Adv_bind(A) <= Adv_DL(B)\n=> 离散对数困难 => 绑定性成立\n\n注意：r=r\'且m!=m\'不可能（否则g^{m-m\'}=1，而m-m\'!=0 mod q）','reduction','承诺方案是密码学的基本原语，广泛应用于零知识证明、安全多方计算等协议中。','信息论证明（隐藏性）+ 规约证明（绑定性）','适用于基于离散对数的承诺方案安全性分析','完美隐藏与计算绑定的权衡是承诺方案设计的基本原则','','approved',145,'2026-03-17 01:47:14.313854','2026-03-17 01:47:14.313854',2);

-- 10.3 提示词模板
INSERT INTO `prompt_templates` VALUES (1,'规约证明生成模板','用于生成标准规约证明的提示词模板，引导模型按照\"假设-规约构造-概率分析\"的框架输出证明','请作为密码学规约证明专家，根据以下描述生成严格的规约证明：\n\n密码学方案/协议描述：\n{input}\n\n请按照以下框架生成证明：\n1. 安全定义：明确要证明的安全性质和对应的安全实验\n2. 困难问题假设：指明所依赖的计算困难问题\n3. 规约构造：详细描述规约算法B如何利用攻击者A来解决困难问题\n   - B如何模拟安全实验的各个阶段\n   - B如何嵌入困难问题实例\n   - B如何从A的输出提取困难问题的解\n4. 概率分析：严格计算规约的成功概率和优势损失\n5. 结论：总结安全性证明的完整逻辑链\n\n要求：逻辑严格，步骤完整，符号使用规范。','reduction','证明生成','approved',89,'2026-03-17 01:47:14.316623','2026-03-17 01:47:14.316623',2),(2,'UC可组合安全证明模板','基于UC框架的可组合安全证明模板，引导生成理想功能定义、模拟器构造和不可区分性证明','请作为UC安全证明专家，根据以下协议描述生成UC框架下的可组合安全证明：\n\n协议描述：\n{input}\n\n请按照UC证明标准框架输出：\n1. 理想功能F定义：\n   - 功能的输入输出接口\n   - 对诚实方和腐败方的处理规则\n   - 与模拟器的交互接口\n\n2. 模拟器S的构造：\n   - 针对每种腐败场景（腐败参与方子集）\n   - S如何与理想功能交互\n   - S如何在环境看来模拟真实协议\n\n3. 不可区分性证明：\n   - 混合论证（Game Hopping）\n   - 每步跳转的计算不可区分性论证\n   - 最终归约到底层假设\n\n4. 安全性结论\n\n要求：明确区分静态腐败和自适应腐败模型，注明CRS/RO等设置假设。','composable','证明生成','approved',67,'2026-03-17 01:47:14.317619','2026-03-17 01:47:14.317619',2),(3,'证明逻辑漏洞检查模板','用于检查密码学证明中的逻辑漏洞，识别常见错误模式','请作为密码学证明审查专家，仔细检查以下证明的逻辑正确性：\n\n证明内容：\n{input}\n\n请从以下维度进行严格审查：\n1. 定义一致性：使用的安全定义是否标准且一致\n2. 假设合理性：所依赖的困难假设是否合理，是否有循环依赖\n3. 规约正确性：规约算法的构造是否正确模拟了安全实验\n4. 概率分析：优势的计算是否准确，是否有隐含的概率损失\n5. 逻辑完整性：证明步骤之间的逻辑推导是否完整\n6. 边界情况：是否遗漏了特殊情况的处理\n\n对每个发现的问题，请给出：\n- 问题所在的具体步骤\n- 问题的严重程度（严重/中等/轻微）\n- 修正建议','general','逻辑校验','approved',112,'2026-03-17 01:47:14.318668','2026-03-17 01:47:14.318668',3),(4,'安全性定义解析模板','帮助用户理解和学习各种密码学安全性定义','请作为密码学教育专家，详细解析以下安全性定义或密码学概念：\n\n概念/定义：\n{input}\n\n请从以下方面进行解析：\n1. 直觉理解：用通俗语言解释这个定义的含义\n2. 形式化定义：给出严格的数学定义，包括安全实验的描述\n3. 与其他定义的关系：比较相关的安全定义，说明强弱关系\n4. 典型满足方案：列举满足此定义的经典密码学方案\n5. 常见误解：指出学习者容易犯的错误\n6. 应用场景：说明此安全定义在实际中的意义\n\n要求：兼顾严格性和可读性。','general','学习辅助','approved',95,'2026-03-17 01:47:14.320170','2026-03-17 01:47:14.320170',3),(5,'混合论证证明生成模板','专门用于生成Game-Hopping风格的混合论证证明','请使用混合论证（Game Hopping）技术，为以下密码学方案生成安全证明：\n\n方案描述：\n{input}\n\n请按照混合论证框架输出：\n1. Game 0：定义原始安全实验\n2. 逐步定义中间游戏（Game 1, Game 2, ...）\n3. 对每一步跳转：\n   - 清楚描述Game i和Game i+1的区别\n   - 证明两个游戏的不可区分性\n   - 指明使用的假设或引理\n4. 最终Game：说明敌手的优势为0或可忽略\n5. 综合：利用三角不等式得出最终安全结论\n\n要求：每步跳转只做一个本质改变，保持证明的清晰和模块化。','reduction','证明生成','approved',56,'2026-03-17 01:47:14.321424','2026-03-17 01:47:14.321424',2),(6,'协议形式化描述模板','将非形式化的协议描述转换为规范的形式化表述','请将以下密码学协议的非形式化描述转换为标准的形式化表述：\n\n非形式化描述：\n{input}\n\n请按照以下格式输出形式化描述：\n1. 参与方定义：明确所有参与方及其角色\n2. 安全参数：列出方案的安全参数\n3. 公共参数/CRS：描述公共设置\n4. 协议流程：\n   - 使用箭头表示消息传递方向\n   - 明确每步的计算操作\n   - 标注所有随机性来源\n5. 正确性要求：协议诚实执行的期望行为\n6. 安全性目标：需要满足的安全性质\n\n使用标准密码学符号和记号。','general','形式化工具','approved',43,'2026-03-17 01:47:14.322420','2026-03-17 01:47:14.322420',3);

-- 10.4 学习笔记
INSERT INTO `notes` VALUES (1,'规约证明的核心思想是反证法：假设方案不安全，利用攻击者构造解决困难问题的算法。关键在于规约算法B的构造，需要做到：1）完美模拟安全实验；2）正确嵌入困难问题实例；3）高效提取解。','2026-03-17 01:47:14.328229','2026-03-17 01:47:14.328229',8,4),(2,'理解规约证明需要注意优势的传递：如果A攻破方案的优势是eps，则B解决困难问题的优势至少是eps的某个多项式函数。这个损失（tightness loss）在实践中很重要。','2026-03-17 01:47:14.329719','2026-03-17 01:47:14.329719',8,5),(3,'UC框架的核心优势是组合定理：如果协议pi UC-实现了功能F，那么在任何使用F的大协议中，可以安全地用pi替换F。这大大简化了复杂系统的安全分析。','2026-03-17 01:47:14.330713','2026-03-17 01:47:14.331209',7,4),(4,'模拟器S的构造是UC证明最具技术性的部分。S需要在不知道诚实方输入的情况下，产生与真实执行不可区分的视图。这通常需要额外的设置假设（如CRS）。','2026-03-17 01:47:14.332202','2026-03-17 01:47:14.332202',7,6),(5,'ElGamal的IND-CPA证明是规约证明的经典范例。DDH假设的嵌入方式很巧妙：当T=g^{ab}时密文合法，T随机时密文与消息独立。','2026-03-17 01:47:14.333217','2026-03-17 01:47:14.333217',6,7);


-- ============================================================
-- 初始化完成
-- ============================================================
SET FOREIGN_KEY_CHECKS = 1;
