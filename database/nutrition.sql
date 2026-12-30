-- 3D AI Intelligent Nutrition Assistant - MySQL / MariaDB database
-- Import on the phpMyAdmin home page, or: mysql -u root < nutrition.sql
-- Creates the database, 12 tables and the USDA food data. No user accounts are included.
-- Existing tables are never dropped: if they already exist, the import stops.

CREATE DATABASE IF NOT EXISTS `nutrition` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE `nutrition`;

-- MariaDB dump 10.19  Distrib 10.4.32-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: nutrition
-- ------------------------------------------------------
-- Server version	10.4.32-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `chat_messages`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `chat_messages` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `conversation_id` int(11) DEFAULT NULL,
  `role` varchar(10) NOT NULL,
  `text` text NOT NULL,
  `meta` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`meta`)),
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `ix_chat_messages_user_id` (`user_id`),
  KEY `ix_chat_messages_conversation_id` (`conversation_id`),
  CONSTRAINT `chat_messages_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `chat_messages_ibfk_2` FOREIGN KEY (`conversation_id`) REFERENCES `conversations` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `chat_messages`
--
-- ORDER BY:  `id`

LOCK TABLES `chat_messages` WRITE;
/*!40000 ALTER TABLE `chat_messages` DISABLE KEYS */;
/*!40000 ALTER TABLE `chat_messages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `conversations`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `conversations` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `title` varchar(80) NOT NULL,
  `state` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`state`)),
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `ix_conversations_user_id` (`user_id`),
  CONSTRAINT `conversations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `conversations`
--
-- ORDER BY:  `id`

LOCK TABLES `conversations` WRITE;
/*!40000 ALTER TABLE `conversations` DISABLE KEYS */;
/*!40000 ALTER TABLE `conversations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `food_nutrients`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `food_nutrients` (
  `food_id` varchar(40) NOT NULL,
  `nutrient_id` varchar(20) NOT NULL,
  `amount_per_100g` double NOT NULL,
  PRIMARY KEY (`food_id`,`nutrient_id`),
  KEY `nutrient_id` (`nutrient_id`),
  CONSTRAINT `food_nutrients_ibfk_1` FOREIGN KEY (`food_id`) REFERENCES `foods` (`id`) ON DELETE CASCADE,
  CONSTRAINT `food_nutrients_ibfk_2` FOREIGN KEY (`nutrient_id`) REFERENCES `nutrients` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `food_nutrients`
--
-- ORDER BY:  `food_id`,`nutrient_id`

LOCK TABLES `food_nutrients` WRITE;
/*!40000 ALTER TABLE `food_nutrients` DISABLE KEYS */;
INSERT INTO `food_nutrients` VALUES ('almonds','calcium',269),('almonds','carbs',21.55),('almonds','fat',49.93),('almonds','fiber',12.5),('almonds','folate',44),('almonds','iron',3.71),('almonds','kcal',579),('almonds','magnesium',270),('almonds','potassium',733),('almonds','protein',21.15),('almonds','sat_fat',3.802),('almonds','sodium',1),('almonds','sugars',4.35),('almonds','vitamin_a',0),('almonds','vitamin_b12',0),('almonds','vitamin_b6',0.137),('almonds','vitamin_c',0),('almonds','vitamin_d',0),('almonds','vitamin_e',25.63),('almonds','vitamin_k',0),('almonds','zinc',3.12),('amaranth','calcium',209),('amaranth','carbs',4.11),('amaranth','fat',0.18),('amaranth','folate',57),('amaranth','iron',2.26),('amaranth','kcal',21),('amaranth','magnesium',55),('amaranth','potassium',641),('amaranth','protein',2.11),('amaranth','sat_fat',0.05),('amaranth','sodium',21),('amaranth','vitamin_a',139),('amaranth','vitamin_b12',0),('amaranth','vitamin_b6',0.177),('amaranth','vitamin_c',41.1),('amaranth','vitamin_d',0),('amaranth','zinc',0.88),('apple','calcium',6),('apple','carbs',13.81),('apple','fat',0.17),('apple','fiber',2.4),('apple','folate',3),('apple','iron',0.12),('apple','kcal',52),('apple','magnesium',5),('apple','potassium',107),('apple','protein',0.26),('apple','sat_fat',0.028),('apple','sodium',1),('apple','sugars',10.39),('apple','vitamin_a',3),('apple','vitamin_b12',0),('apple','vitamin_b6',0.041),('apple','vitamin_c',4.6),('apple','vitamin_d',0),('apple','vitamin_e',0.18),('apple','vitamin_k',2.2),('apple','zinc',0.04),('avocado','calcium',12),('avocado','carbs',8.53),('avocado','fat',14.66),('avocado','fiber',6.7),('avocado','folate',81),('avocado','iron',0.55),('avocado','kcal',160),('avocado','magnesium',29),('avocado','potassium',485),('avocado','protein',2),('avocado','sat_fat',2.126),('avocado','sodium',7),('avocado','sugars',0.66),('avocado','vitamin_a',7),('avocado','vitamin_b12',0),('avocado','vitamin_b6',0.257),('avocado','vitamin_c',10),('avocado','vitamin_d',0),('avocado','vitamin_e',2.07),('avocado','vitamin_k',21),('avocado','zinc',0.64),('banana','calcium',5),('banana','carbs',22.84),('banana','fat',0.33),('banana','fiber',2.6),('banana','folate',20),('banana','iron',0.26),('banana','kcal',89),('banana','magnesium',27),('banana','potassium',358),('banana','protein',1.09),('banana','sat_fat',0.112),('banana','sodium',1),('banana','sugars',12.23),('banana','vitamin_a',3),('banana','vitamin_b12',0),('banana','vitamin_b6',0.367),('banana','vitamin_c',8.7),('banana','vitamin_d',0),('banana','vitamin_e',0.1),('banana','vitamin_k',0.5),('banana','zinc',0.15),('beef','calcium',18),('beef','carbs',0),('beef','fat',15.41),('beef','fiber',0),('beef','folate',9),('beef','iron',2.6),('beef','kcal',250),('beef','magnesium',21),('beef','potassium',318),('beef','protein',25.93),('beef','sat_fat',5.895),('beef','sodium',72),('beef','sugars',0),('beef','vitamin_a',3),('beef','vitamin_b12',2.64),('beef','vitamin_b6',0.382),('beef','vitamin_c',0),('beef','vitamin_d',0),('beef','vitamin_e',0.12),('beef','vitamin_k',1.2),('beef','zinc',6.31),('beef_liver','calcium',6),('beef_liver','carbs',5.13),('beef_liver','fat',5.26),('beef_liver','fiber',0),('beef_liver','folate',253),('beef_liver','iron',6.54),('beef_liver','kcal',191),('beef_liver','magnesium',21),('beef_liver','potassium',352),('beef_liver','protein',29.08),('beef_liver','sat_fat',2.947),('beef_liver','sodium',79),('beef_liver','sugars',0),('beef_liver','vitamin_a',9442),('beef_liver','vitamin_b12',70.58),('beef_liver','vitamin_b6',1.017),('beef_liver','vitamin_c',1.9),('beef_liver','vitamin_d',1.2),('beef_liver','vitamin_e',0.51),('beef_liver','vitamin_k',3.3),('beef_liver','zinc',5.3),('beetroot','calcium',16),('beetroot','carbs',9.96),('beetroot','fat',0.18),('beetroot','fiber',2),('beetroot','folate',80),('beetroot','iron',0.79),('beetroot','kcal',44),('beetroot','magnesium',23),('beetroot','potassium',305),('beetroot','protein',1.68),('beetroot','sat_fat',0.028),('beetroot','sodium',77),('beetroot','sugars',7.96),('beetroot','vitamin_a',2),('beetroot','vitamin_b12',0),('beetroot','vitamin_b6',0.067),('beetroot','vitamin_c',3.6),('beetroot','vitamin_d',0),('beetroot','vitamin_e',0.04),('beetroot','vitamin_k',0.2),('beetroot','zinc',0.35),('bell_pepper','calcium',7),('bell_pepper','carbs',6.03),('bell_pepper','fat',0.3),('bell_pepper','fiber',2.1),('bell_pepper','folate',46),('bell_pepper','iron',0.43),('bell_pepper','kcal',31),('bell_pepper','magnesium',12),('bell_pepper','potassium',211),('bell_pepper','protein',0.99),('bell_pepper','sat_fat',0.027),('bell_pepper','sodium',4),('bell_pepper','sugars',4.2),('bell_pepper','vitamin_a',157),('bell_pepper','vitamin_b12',0),('bell_pepper','vitamin_b6',0.291),('bell_pepper','vitamin_c',127.7),('bell_pepper','vitamin_d',0),('bell_pepper','vitamin_e',1.58),('bell_pepper','vitamin_k',4.9),('bell_pepper','zinc',0.25),('black_beans','calcium',27),('black_beans','carbs',23.71),('black_beans','fat',0.54),('black_beans','fiber',8.7),('black_beans','folate',149),('black_beans','iron',2.1),('black_beans','kcal',132),('black_beans','magnesium',70),('black_beans','potassium',355),('black_beans','protein',8.86),('black_beans','sat_fat',0.139),('black_beans','sodium',1),('black_beans','sugars',0.32),('black_beans','vitamin_a',0),('black_beans','vitamin_b12',0),('black_beans','vitamin_b6',0.069),('black_beans','vitamin_c',0),('black_beans','vitamin_d',0),('black_beans','vitamin_e',0.87),('black_beans','vitamin_k',3.3),('black_beans','zinc',1.12),('broccoli','calcium',47),('broccoli','carbs',6.64),('broccoli','fat',0.37),('broccoli','fiber',2.6),('broccoli','folate',63),('broccoli','iron',0.73),('broccoli','kcal',34),('broccoli','magnesium',21),('broccoli','potassium',316),('broccoli','protein',2.82),('broccoli','sat_fat',0.039),('broccoli','sodium',33),('broccoli','sugars',1.7),('broccoli','vitamin_a',31),('broccoli','vitamin_b12',0),('broccoli','vitamin_b6',0.175),('broccoli','vitamin_c',89.2),('broccoli','vitamin_d',0),('broccoli','vitamin_e',0.78),('broccoli','vitamin_k',101.6),('broccoli','zinc',0.41),('brown_rice','calcium',3),('brown_rice','carbs',25.58),('brown_rice','fat',0.97),('brown_rice','fiber',1.6),('brown_rice','folate',9),('brown_rice','iron',0.56),('brown_rice','kcal',123),('brown_rice','magnesium',39),('brown_rice','potassium',86),('brown_rice','protein',2.74),('brown_rice','sat_fat',0.26),('brown_rice','sodium',4),('brown_rice','sugars',0.24),('brown_rice','vitamin_a',0),('brown_rice','vitamin_b12',0),('brown_rice','vitamin_b6',0.123),('brown_rice','vitamin_c',0),('brown_rice','vitamin_d',0),('brown_rice','vitamin_e',0.17),('brown_rice','vitamin_k',0.2),('brown_rice','zinc',0.71),('burger','calcium',62),('burger','carbs',31.5),('burger','fat',12.01),('burger','fiber',1.7),('burger','folate',80),('burger','iron',3.06),('burger','kcal',297),('burger','magnesium',27),('burger','potassium',197),('burger','protein',16.52),('burger','sat_fat',4.493),('burger','sodium',331),('burger','sugars',4.88),('burger','vitamin_a',9),('burger','vitamin_b12',0.89),('burger','vitamin_b6',0.212),('burger','vitamin_c',0),('burger','vitamin_d',0.1),('burger','vitamin_e',0.38),('burger','vitamin_k',4.9),('burger','zinc',2.52),('butter','calcium',24),('butter','carbs',0.06),('butter','fat',81.11),('butter','fiber',0),('butter','folate',3),('butter','iron',0.02),('butter','kcal',717),('butter','magnesium',2),('butter','potassium',24),('butter','protein',0.85),('butter','sat_fat',51.368),('butter','sodium',643),('butter','sugars',0.06),('butter','vitamin_a',684),('butter','vitamin_b12',0.17),('butter','vitamin_b6',0.003),('butter','vitamin_c',0),('butter','vitamin_d',0),('butter','vitamin_e',2.32),('butter','vitamin_k',7),('butter','zinc',0.09),('cabbage','calcium',48),('cabbage','carbs',5.51),('cabbage','fat',0.06),('cabbage','fiber',1.9),('cabbage','folate',30),('cabbage','iron',0.17),('cabbage','kcal',23),('cabbage','magnesium',15),('cabbage','potassium',196),('cabbage','protein',1.27),('cabbage','sat_fat',0),('cabbage','sodium',8),('cabbage','sugars',2.79),('cabbage','vitamin_a',4),('cabbage','vitamin_b12',0),('cabbage','vitamin_b6',0.112),('cabbage','vitamin_c',37.5),('cabbage','vitamin_d',0),('cabbage','vitamin_e',0.14),('cabbage','vitamin_k',108.7),('cabbage','zinc',0.2),('carrot','calcium',33),('carrot','carbs',9.58),('carrot','fat',0.24),('carrot','fiber',2.8),('carrot','folate',19),('carrot','iron',0.3),('carrot','kcal',41),('carrot','magnesium',12),('carrot','potassium',320),('carrot','protein',0.93),('carrot','sat_fat',0.037),('carrot','sodium',69),('carrot','sugars',4.74),('carrot','vitamin_a',835),('carrot','vitamin_b12',0),('carrot','vitamin_b6',0.138),('carrot','vitamin_c',5.9),('carrot','vitamin_d',0),('carrot','vitamin_e',0.66),('carrot','vitamin_k',13.2),('carrot','zinc',0.24),('cashews','calcium',45),('cashews','carbs',32.69),('cashews','fat',46.35),('cashews','fiber',3),('cashews','folate',69),('cashews','iron',6),('cashews','kcal',574),('cashews','magnesium',260),('cashews','potassium',565),('cashews','protein',15.31),('cashews','sat_fat',9.157),('cashews','sodium',16),('cashews','sugars',5.01),('cashews','vitamin_a',0),('cashews','vitamin_b12',0),('cashews','vitamin_b6',0.256),('cashews','vitamin_c',0),('cashews','vitamin_d',0),('cashews','vitamin_e',0.92),('cashews','vitamin_k',34.7),('cashews','zinc',5.6),('cassava','calcium',16),('cassava','carbs',38.06),('cassava','fat',0.28),('cassava','fiber',1.8),('cassava','folate',27),('cassava','iron',0.27),('cassava','kcal',160),('cassava','magnesium',21),('cassava','potassium',271),('cassava','protein',1.36),('cassava','sat_fat',0.074),('cassava','sodium',14),('cassava','sugars',1.7),('cassava','vitamin_a',1),('cassava','vitamin_b12',0),('cassava','vitamin_b6',0.088),('cassava','vitamin_c',20.6),('cassava','vitamin_d',0),('cassava','vitamin_e',0.19),('cassava','vitamin_k',1.9),('cassava','zinc',0.34),('cauliflower','calcium',22),('cauliflower','carbs',4.97),('cauliflower','fat',0.28),('cauliflower','fiber',2),('cauliflower','folate',57),('cauliflower','iron',0.42),('cauliflower','kcal',25),('cauliflower','magnesium',15),('cauliflower','potassium',299),('cauliflower','protein',1.92),('cauliflower','sat_fat',0.13),('cauliflower','sodium',30),('cauliflower','sugars',1.91),('cauliflower','vitamin_a',0),('cauliflower','vitamin_b12',0),('cauliflower','vitamin_b6',0.184),('cauliflower','vitamin_c',48.2),('cauliflower','vitamin_d',0),('cauliflower','vitamin_e',0.08),('cauliflower','vitamin_k',15.5),('cauliflower','zinc',0.27),('cheese','calcium',710),('cheese','carbs',3.09),('cheese','fat',33.31),('cheese','fiber',0),('cheese','folate',27),('cheese','iron',0.14),('cheese','kcal',404),('cheese','magnesium',27),('cheese','potassium',76),('cheese','protein',22.87),('cheese','sat_fat',18.867),('cheese','sodium',653),('cheese','sugars',0.48),('cheese','vitamin_a',330),('cheese','vitamin_b12',1.1),('cheese','vitamin_b6',0.066),('cheese','vitamin_c',0),('cheese','vitamin_d',0.6),('cheese','vitamin_e',0.71),('cheese','vitamin_k',2.4),('cheese','zinc',3.64),('chia','calcium',631),('chia','carbs',42.12),('chia','fat',30.74),('chia','fiber',34.4),('chia','folate',49),('chia','iron',7.72),('chia','kcal',486),('chia','magnesium',335),('chia','potassium',407),('chia','protein',16.54),('chia','sat_fat',3.33),('chia','sodium',16),('chia','vitamin_b12',0),('chia','vitamin_c',1.6),('chia','vitamin_e',0.5),('chia','zinc',4.58),('chicken','calcium',15),('chicken','carbs',0),('chicken','fat',3.57),('chicken','fiber',0),('chicken','folate',4),('chicken','iron',1.04),('chicken','kcal',165),('chicken','magnesium',29),('chicken','potassium',256),('chicken','protein',31.02),('chicken','sat_fat',1.01),('chicken','sodium',74),('chicken','sugars',0),('chicken','vitamin_a',6),('chicken','vitamin_b12',0.34),('chicken','vitamin_b6',0.6),('chicken','vitamin_c',0),('chicken','vitamin_d',0.1),('chicken','vitamin_e',0.27),('chicken','vitamin_k',0.3),('chicken','zinc',1),('chickpeas','calcium',49),('chickpeas','carbs',27.42),('chickpeas','fat',2.59),('chickpeas','fiber',7.6),('chickpeas','folate',172),('chickpeas','iron',2.89),('chickpeas','kcal',164),('chickpeas','magnesium',48),('chickpeas','potassium',291),('chickpeas','protein',8.86),('chickpeas','sat_fat',0.269),('chickpeas','sodium',7),('chickpeas','sugars',4.8),('chickpeas','vitamin_a',1),('chickpeas','vitamin_b12',0),('chickpeas','vitamin_b6',0.139),('chickpeas','vitamin_c',1.3),('chickpeas','vitamin_d',0),('chickpeas','vitamin_e',0.35),('chickpeas','vitamin_k',4),('chickpeas','zinc',1.53),('cola','calcium',1),('cola','carbs',10.36),('cola','fat',0.25),('cola','fiber',0),('cola','folate',0),('cola','iron',0.02),('cola','kcal',42),('cola','magnesium',0),('cola','potassium',5),('cola','protein',0),('cola','sat_fat',0),('cola','sodium',3),('cola','sugars',9.94),('cola','vitamin_a',0),('cola','vitamin_b12',0),('cola','vitamin_b6',0),('cola','vitamin_c',0),('cola','vitamin_d',0),('cola','vitamin_e',0),('cola','vitamin_k',0),('cola','zinc',0.09),('cucumber','calcium',16),('cucumber','carbs',3.63),('cucumber','fat',0.11),('cucumber','fiber',0.5),('cucumber','folate',7),('cucumber','iron',0.28),('cucumber','kcal',15),('cucumber','magnesium',13),('cucumber','potassium',147),('cucumber','protein',0.65),('cucumber','sat_fat',0.037),('cucumber','sodium',2),('cucumber','sugars',1.67),('cucumber','vitamin_a',5),('cucumber','vitamin_b12',0),('cucumber','vitamin_b6',0.04),('cucumber','vitamin_c',2.8),('cucumber','vitamin_d',0),('cucumber','vitamin_e',0.03),('cucumber','vitamin_k',16.4),('cucumber','zinc',0.2),('dark_chocolate','calcium',73),('dark_chocolate','carbs',45.9),('dark_chocolate','fat',42.63),('dark_chocolate','fiber',10.9),('dark_chocolate','iron',11.9),('dark_chocolate','kcal',598),('dark_chocolate','magnesium',228),('dark_chocolate','potassium',715),('dark_chocolate','protein',7.79),('dark_chocolate','sat_fat',24.489),('dark_chocolate','sodium',20),('dark_chocolate','sugars',23.99),('dark_chocolate','vitamin_a',2),('dark_chocolate','vitamin_b12',0.28),('dark_chocolate','vitamin_b6',0.038),('dark_chocolate','vitamin_e',0.59),('dark_chocolate','vitamin_k',7.3),('dark_chocolate','zinc',3.31),('egg','calcium',50),('egg','carbs',1.12),('egg','fat',10.61),('egg','fiber',0),('egg','folate',44),('egg','iron',1.19),('egg','kcal',155),('egg','magnesium',10),('egg','potassium',126),('egg','protein',12.58),('egg','sat_fat',3.267),('egg','sodium',124),('egg','sugars',1.12),('egg','vitamin_a',149),('egg','vitamin_b12',1.11),('egg','vitamin_b6',0.121),('egg','vitamin_c',0),('egg','vitamin_d',2.2),('egg','vitamin_e',1.03),('egg','vitamin_k',0.3),('egg','zinc',1.05),('eggplant','calcium',6),('eggplant','carbs',8.73),('eggplant','fat',0.23),('eggplant','fiber',2.5),('eggplant','folate',14),('eggplant','iron',0.25),('eggplant','kcal',35),('eggplant','magnesium',11),('eggplant','potassium',123),('eggplant','protein',0.83),('eggplant','sat_fat',0.044),('eggplant','sodium',1),('eggplant','sugars',3.2),('eggplant','vitamin_a',2),('eggplant','vitamin_b12',0),('eggplant','vitamin_b6',0.086),('eggplant','vitamin_c',1.3),('eggplant','vitamin_d',0),('eggplant','vitamin_e',0.41),('eggplant','vitamin_k',2.9),('eggplant','zinc',0.12),('fries','calcium',18),('fries','carbs',41.44),('fries','fat',14.73),('fries','fiber',3.8),('fries','folate',30),('fries','iron',0.81),('fries','kcal',312),('fries','magnesium',35),('fries','potassium',579),('fries','protein',3.43),('fries','sat_fat',2.336),('fries','sodium',210),('fries','sugars',0.3),('fries','vitamin_a',0),('fries','vitamin_b12',0),('fries','vitamin_b6',0.372),('fries','vitamin_c',4.7),('fries','vitamin_d',0),('fries','vitamin_e',1.67),('fries','vitamin_k',11.2),('fries','zinc',0.5),('goat','calcium',17),('goat','carbs',0),('goat','fat',3.03),('goat','fiber',0),('goat','folate',5),('goat','iron',3.73),('goat','kcal',143),('goat','magnesium',0),('goat','potassium',405),('goat','protein',27.1),('goat','sat_fat',0.93),('goat','sodium',86),('goat','sugars',0),('goat','vitamin_a',0),('goat','vitamin_b12',1.19),('goat','vitamin_b6',0),('goat','vitamin_c',0),('goat','vitamin_d',0),('goat','vitamin_e',0.34),('goat','vitamin_k',1.2),('goat','zinc',5.27),('grapes','calcium',10),('grapes','carbs',18.1),('grapes','fat',0.16),('grapes','fiber',0.9),('grapes','folate',2),('grapes','iron',0.36),('grapes','kcal',69),('grapes','magnesium',7),('grapes','potassium',191),('grapes','protein',0.72),('grapes','sat_fat',0.054),('grapes','sodium',2),('grapes','sugars',15.48),('grapes','vitamin_a',3),('grapes','vitamin_b12',0),('grapes','vitamin_b6',0.086),('grapes','vitamin_c',3.2),('grapes','vitamin_d',0),('grapes','vitamin_e',0.19),('grapes','vitamin_k',14.6),('grapes','zinc',0.07),('green_peas','calcium',27),('green_peas','carbs',15.63),('green_peas','fat',0.22),('green_peas','fiber',5.5),('green_peas','folate',63),('green_peas','iron',1.54),('green_peas','kcal',84),('green_peas','magnesium',39),('green_peas','potassium',271),('green_peas','protein',5.36),('green_peas','sat_fat',0.039),('green_peas','sodium',3),('green_peas','sugars',5.93),('green_peas','vitamin_a',40),('green_peas','vitamin_b12',0),('green_peas','vitamin_b6',0.216),('green_peas','vitamin_c',14.2),('green_peas','vitamin_d',0),('green_peas','vitamin_e',0.14),('green_peas','vitamin_k',25.9),('green_peas','zinc',1.19),('guava','calcium',18),('guava','carbs',14.32),('guava','fat',0.95),('guava','fiber',5.4),('guava','folate',49),('guava','iron',0.26),('guava','kcal',68),('guava','magnesium',22),('guava','potassium',417),('guava','protein',2.55),('guava','sat_fat',0.272),('guava','sodium',2),('guava','sugars',8.92),('guava','vitamin_a',31),('guava','vitamin_b12',0),('guava','vitamin_b6',0.11),('guava','vitamin_c',228.3),('guava','vitamin_d',0),('guava','vitamin_e',0.73),('guava','vitamin_k',2.6),('guava','zinc',0.23),('honey','calcium',6),('honey','carbs',82.4),('honey','fat',0),('honey','fiber',0.2),('honey','folate',2),('honey','iron',0.42),('honey','kcal',304),('honey','magnesium',2),('honey','potassium',52),('honey','protein',0.3),('honey','sat_fat',0),('honey','sodium',4),('honey','sugars',82.12),('honey','vitamin_a',0),('honey','vitamin_b12',0),('honey','vitamin_b6',0.024),('honey','vitamin_c',0.5),('honey','vitamin_d',0),('honey','vitamin_e',0),('honey','vitamin_k',0),('honey','zinc',0.22),('kale','calcium',72),('kale','carbs',5.63),('kale','fat',0.4),('kale','fiber',2),('kale','folate',13),('kale','iron',0.9),('kale','kcal',28),('kale','magnesium',18),('kale','potassium',228),('kale','protein',1.9),('kale','sat_fat',0.052),('kale','sodium',23),('kale','sugars',1.25),('kale','vitamin_a',681),('kale','vitamin_b12',0),('kale','vitamin_b6',0.138),('kale','vitamin_c',41),('kale','vitamin_d',0),('kale','vitamin_e',0.85),('kale','vitamin_k',817),('kale','zinc',0.24),('kidney_beans','calcium',35),('kidney_beans','carbs',22.8),('kidney_beans','fat',0.5),('kidney_beans','fiber',6.4),('kidney_beans','folate',130),('kidney_beans','iron',2.22),('kidney_beans','kcal',127),('kidney_beans','magnesium',42),('kidney_beans','potassium',405),('kidney_beans','protein',8.67),('kidney_beans','sat_fat',0.073),('kidney_beans','sodium',1),('kidney_beans','sugars',0.32),('kidney_beans','vitamin_a',0),('kidney_beans','vitamin_b12',0),('kidney_beans','vitamin_b6',0.12),('kidney_beans','vitamin_c',1.2),('kidney_beans','vitamin_d',0),('kidney_beans','vitamin_e',0.03),('kidney_beans','vitamin_k',8.4),('kidney_beans','zinc',1),('lemon','calcium',26),('lemon','carbs',9.32),('lemon','fat',0.3),('lemon','fiber',2.8),('lemon','folate',11),('lemon','iron',0.6),('lemon','kcal',29),('lemon','magnesium',8),('lemon','potassium',138),('lemon','protein',1.1),('lemon','sat_fat',0.039),('lemon','sodium',2),('lemon','sugars',2.5),('lemon','vitamin_a',1),('lemon','vitamin_b12',0),('lemon','vitamin_b6',0.08),('lemon','vitamin_c',53),('lemon','vitamin_d',0),('lemon','vitamin_e',0.15),('lemon','vitamin_k',0),('lemon','zinc',0.06),('lentils','calcium',19),('lentils','carbs',20.13),('lentils','fat',0.38),('lentils','fiber',7.9),('lentils','folate',181),('lentils','iron',3.33),('lentils','kcal',116),('lentils','magnesium',36),('lentils','potassium',369),('lentils','protein',9.02),('lentils','sat_fat',0.053),('lentils','sodium',2),('lentils','sugars',1.8),('lentils','vitamin_a',0),('lentils','vitamin_b12',0),('lentils','vitamin_b6',0.178),('lentils','vitamin_c',1.5),('lentils','vitamin_d',0),('lentils','vitamin_e',0.11),('lentils','vitamin_k',1.7),('lentils','zinc',1.27),('lettuce','calcium',33),('lettuce','carbs',3.29),('lettuce','fat',0.3),('lettuce','fiber',2.1),('lettuce','folate',136),('lettuce','iron',0.97),('lettuce','kcal',17),('lettuce','magnesium',14),('lettuce','potassium',247),('lettuce','protein',1.23),('lettuce','sat_fat',0.039),('lettuce','sodium',8),('lettuce','sugars',1.19),('lettuce','vitamin_a',436),('lettuce','vitamin_b12',0),('lettuce','vitamin_b6',0.074),('lettuce','vitamin_c',4),('lettuce','vitamin_d',0),('lettuce','vitamin_e',0.13),('lettuce','vitamin_k',102.5),('lettuce','zinc',0.23),('maize_flour','calcium',6),('maize_flour','carbs',76.89),('maize_flour','fat',3.59),('maize_flour','fiber',7.3),('maize_flour','folate',25),('maize_flour','iron',3.45),('maize_flour','kcal',362),('maize_flour','magnesium',127),('maize_flour','potassium',287),('maize_flour','protein',8.12),('maize_flour','sat_fat',0.505),('maize_flour','sodium',35),('maize_flour','sugars',0.64),('maize_flour','vitamin_a',0),('maize_flour','vitamin_b12',0),('maize_flour','vitamin_b6',0.304),('maize_flour','vitamin_c',0),('maize_flour','vitamin_d',0),('maize_flour','vitamin_e',0.42),('maize_flour','vitamin_k',0.3),('maize_flour','zinc',1.82),('mango','calcium',11),('mango','carbs',14.98),('mango','fat',0.38),('mango','fiber',1.6),('mango','folate',43),('mango','iron',0.16),('mango','kcal',60),('mango','magnesium',10),('mango','potassium',168),('mango','protein',0.82),('mango','sat_fat',0.092),('mango','sodium',1),('mango','sugars',13.66),('mango','vitamin_a',54),('mango','vitamin_b12',0),('mango','vitamin_b6',0.119),('mango','vitamin_c',36.4),('mango','vitamin_d',0),('mango','vitamin_e',0.9),('mango','vitamin_k',4.2),('mango','zinc',0.09),('milk','calcium',113),('milk','carbs',4.8),('milk','fat',3.25),('milk','fiber',0),('milk','folate',5),('milk','iron',0.03),('milk','kcal',61),('milk','magnesium',10),('milk','potassium',132),('milk','protein',3.15),('milk','sat_fat',1.865),('milk','sodium',43),('milk','sugars',5.05),('milk','vitamin_a',46),('milk','vitamin_b12',0.45),('milk','vitamin_b6',0.036),('milk','vitamin_c',0),('milk','vitamin_d',1.3),('milk','vitamin_e',0.07),('milk','vitamin_k',0.3),('milk','zinc',0.37),('millet','calcium',3),('millet','carbs',23.67),('millet','fat',1),('millet','fiber',1.3),('millet','folate',19),('millet','iron',0.63),('millet','kcal',119),('millet','magnesium',44),('millet','potassium',62),('millet','protein',3.51),('millet','sat_fat',0.172),('millet','sodium',2),('millet','sugars',0.13),('millet','vitamin_a',0),('millet','vitamin_b12',0),('millet','vitamin_b6',0.108),('millet','vitamin_c',0),('millet','vitamin_d',0),('millet','vitamin_e',0.02),('millet','vitamin_k',0.3),('millet','zinc',0.91),('mushrooms','calcium',3),('mushrooms','carbs',3.26),('mushrooms','fat',0.34),('mushrooms','fiber',1),('mushrooms','folate',17),('mushrooms','iron',0.5),('mushrooms','kcal',22),('mushrooms','magnesium',9),('mushrooms','potassium',318),('mushrooms','protein',3.09),('mushrooms','sat_fat',0.05),('mushrooms','sodium',5),('mushrooms','sugars',1.98),('mushrooms','vitamin_a',0),('mushrooms','vitamin_b12',0.04),('mushrooms','vitamin_b6',0.104),('mushrooms','vitamin_c',2.1),('mushrooms','vitamin_d',0.2),('mushrooms','vitamin_e',0.01),('mushrooms','vitamin_k',0),('mushrooms','zinc',0.52),('oats','calcium',54),('oats','carbs',66.27),('oats','fat',6.9),('oats','fiber',10.6),('oats','folate',56),('oats','iron',4.72),('oats','kcal',389),('oats','magnesium',177),('oats','potassium',429),('oats','protein',16.89),('oats','sat_fat',1.217),('oats','sodium',2),('oats','vitamin_a',0),('oats','vitamin_b12',0),('oats','vitamin_b6',0.119),('oats','vitamin_c',0),('oats','vitamin_d',0),('oats','zinc',3.97),('okra','calcium',77),('okra','carbs',4.51),('okra','fat',0.21),('okra','fiber',2.5),('okra','folate',46),('okra','iron',0.28),('okra','kcal',22),('okra','magnesium',36),('okra','potassium',135),('okra','protein',1.87),('okra','sat_fat',0.045),('okra','sodium',6),('okra','sugars',2.4),('okra','vitamin_a',14),('okra','vitamin_b12',0),('okra','vitamin_b6',0.187),('okra','vitamin_c',16.3),('okra','vitamin_d',0),('okra','vitamin_e',0.27),('okra','vitamin_k',40),('okra','zinc',0.43),('olive_oil','calcium',1),('olive_oil','carbs',0),('olive_oil','fat',100),('olive_oil','fiber',0),('olive_oil','folate',0),('olive_oil','iron',0.56),('olive_oil','kcal',884),('olive_oil','magnesium',0),('olive_oil','potassium',1),('olive_oil','protein',0),('olive_oil','sat_fat',13.808),('olive_oil','sodium',2),('olive_oil','sugars',0),('olive_oil','vitamin_a',0),('olive_oil','vitamin_b12',0),('olive_oil','vitamin_b6',0),('olive_oil','vitamin_c',0),('olive_oil','vitamin_d',0),('olive_oil','vitamin_e',14.35),('olive_oil','vitamin_k',60.2),('olive_oil','zinc',0),('onion','calcium',23),('onion','carbs',9.34),('onion','fat',0.1),('onion','fiber',1.7),('onion','folate',19),('onion','iron',0.21),('onion','kcal',40),('onion','magnesium',10),('onion','potassium',146),('onion','protein',1.1),('onion','sat_fat',0.042),('onion','sodium',4),('onion','sugars',4.24),('onion','vitamin_a',0),('onion','vitamin_b12',0),('onion','vitamin_b6',0.12),('onion','vitamin_c',7.4),('onion','vitamin_d',0),('onion','vitamin_e',0.02),('onion','vitamin_k',0.4),('onion','zinc',0.17),('orange','calcium',40),('orange','carbs',11.75),('orange','fat',0.12),('orange','fiber',2.4),('orange','folate',30),('orange','iron',0.1),('orange','kcal',47),('orange','magnesium',10),('orange','potassium',181),('orange','protein',0.94),('orange','sat_fat',0.015),('orange','sodium',0),('orange','sugars',9.35),('orange','vitamin_a',11),('orange','vitamin_b12',0),('orange','vitamin_b6',0.06),('orange','vitamin_c',53.2),('orange','vitamin_d',0),('orange','vitamin_e',0.18),('orange','vitamin_k',0),('orange','zinc',0.07),('papaya','calcium',20),('papaya','carbs',10.82),('papaya','fat',0.26),('papaya','fiber',1.7),('papaya','folate',37),('papaya','iron',0.25),('papaya','kcal',43),('papaya','magnesium',21),('papaya','potassium',182),('papaya','protein',0.47),('papaya','sat_fat',0.081),('papaya','sodium',8),('papaya','sugars',7.82),('papaya','vitamin_a',47),('papaya','vitamin_b12',0),('papaya','vitamin_b6',0.038),('papaya','vitamin_c',60.9),('papaya','vitamin_d',0),('papaya','vitamin_e',0.3),('papaya','vitamin_k',2.6),('papaya','zinc',0.08),('passion_fruit','calcium',12),('passion_fruit','carbs',23.38),('passion_fruit','fat',0.7),('passion_fruit','fiber',10.4),('passion_fruit','folate',14),('passion_fruit','iron',1.6),('passion_fruit','kcal',97),('passion_fruit','magnesium',29),('passion_fruit','potassium',348),('passion_fruit','protein',2.2),('passion_fruit','sat_fat',0.059),('passion_fruit','sodium',28),('passion_fruit','sugars',11.2),('passion_fruit','vitamin_a',64),('passion_fruit','vitamin_b12',0),('passion_fruit','vitamin_b6',0.1),('passion_fruit','vitamin_c',30),('passion_fruit','vitamin_d',0),('passion_fruit','vitamin_e',0.02),('passion_fruit','vitamin_k',0.7),('passion_fruit','zinc',0.1),('pasta','calcium',7),('pasta','carbs',30.86),('pasta','fat',0.93),('pasta','fiber',1.8),('pasta','folate',73),('pasta','iron',1.28),('pasta','kcal',158),('pasta','magnesium',18),('pasta','potassium',44),('pasta','protein',5.8),('pasta','sat_fat',0.176),('pasta','sodium',1),('pasta','sugars',0.56),('pasta','vitamin_a',0),('pasta','vitamin_b12',0),('pasta','vitamin_b6',0.049),('pasta','vitamin_c',0),('pasta','vitamin_d',0),('pasta','vitamin_e',0.06),('pasta','vitamin_k',0),('pasta','zinc',0.51),('peanuts','calcium',58),('peanuts','carbs',21.26),('peanuts','fat',49.66),('peanuts','fiber',8.4),('peanuts','folate',97),('peanuts','iron',1.58),('peanuts','kcal',587),('peanuts','magnesium',178),('peanuts','potassium',634),('peanuts','protein',24.35),('peanuts','sat_fat',7.723),('peanuts','sodium',6),('peanuts','sugars',4.9),('peanuts','vitamin_a',0),('peanuts','vitamin_b12',0),('peanuts','vitamin_b6',0.466),('peanuts','vitamin_c',0),('peanuts','vitamin_d',0),('peanuts','vitamin_e',4.93),('peanuts','vitamin_k',0),('peanuts','zinc',2.77),('peanut_butter','calcium',49),('peanut_butter','carbs',22.31),('peanut_butter','fat',51.36),('peanut_butter','fiber',5),('peanut_butter','folate',87),('peanut_butter','iron',1.74),('peanut_butter','kcal',598),('peanut_butter','magnesium',168),('peanut_butter','potassium',558),('peanut_butter','protein',22.21),('peanut_butter','sat_fat',10.325),('peanut_butter','sodium',17),('peanut_butter','sugars',10.49),('peanut_butter','vitamin_a',0),('peanut_butter','vitamin_b12',0),('peanut_butter','vitamin_b6',0.441),('peanut_butter','vitamin_c',0),('peanut_butter','vitamin_d',0),('peanut_butter','vitamin_e',9.1),('peanut_butter','vitamin_k',0.3),('peanut_butter','zinc',2.51),('pear','calcium',9),('pear','carbs',15.23),('pear','fat',0.14),('pear','fiber',3.1),('pear','folate',7),('pear','iron',0.18),('pear','kcal',57),('pear','magnesium',7),('pear','potassium',116),('pear','protein',0.36),('pear','sat_fat',0.022),('pear','sodium',1),('pear','sugars',9.75),('pear','vitamin_a',1),('pear','vitamin_b12',0),('pear','vitamin_b6',0.029),('pear','vitamin_c',4.3),('pear','vitamin_d',0),('pear','vitamin_e',0.12),('pear','vitamin_k',4.4),('pear','zinc',0.1),('pineapple','calcium',13),('pineapple','carbs',13.12),('pineapple','fat',0.12),('pineapple','fiber',1.4),('pineapple','folate',18),('pineapple','iron',0.29),('pineapple','kcal',50),('pineapple','magnesium',12),('pineapple','potassium',109),('pineapple','protein',0.54),('pineapple','sat_fat',0.009),('pineapple','sodium',1),('pineapple','sugars',9.85),('pineapple','vitamin_a',3),('pineapple','vitamin_b12',0),('pineapple','vitamin_b6',0.112),('pineapple','vitamin_c',47.8),('pineapple','vitamin_d',0),('pineapple','vitamin_e',0.02),('pineapple','vitamin_k',0.7),('pineapple','zinc',0.12),('pizza','calcium',288),('pizza','carbs',31.2),('pizza','fat',13.95),('pizza','fiber',2.5),('pizza','folate',96),('pizza','iron',1.71),('pizza','kcal',302),('pizza','magnesium',24),('pizza','potassium',199),('pizza','protein',12.85),('pizza','sat_fat',6.224),('pizza','sodium',742),('pizza','sugars',3.61),('pizza','vitamin_a',72),('pizza','vitamin_b12',0.57),('pizza','vitamin_b6',0.065),('pizza','vitamin_c',3),('pizza','vitamin_d',0),('pizza','vitamin_e',1.29),('pizza','vitamin_k',9.7),('pizza','zinc',1.59),('plantain','calcium',2),('plantain','carbs',31.15),('plantain','fat',0.18),('plantain','fiber',2.3),('plantain','folate',26),('plantain','iron',0.58),('plantain','kcal',116),('plantain','magnesium',32),('plantain','potassium',465),('plantain','protein',0.79),('plantain','sat_fat',0.069),('plantain','sodium',5),('plantain','sugars',14),('plantain','vitamin_a',45),('plantain','vitamin_b12',0),('plantain','vitamin_b6',0.24),('plantain','vitamin_c',10.9),('plantain','vitamin_d',0),('plantain','vitamin_e',0.13),('plantain','vitamin_k',0.7),('plantain','zinc',0.13),('potatoes','calcium',5),('potatoes','carbs',20.13),('potatoes','fat',0.1),('potatoes','fiber',1.8),('potatoes','folate',10),('potatoes','iron',0.31),('potatoes','kcal',87),('potatoes','magnesium',22),('potatoes','potassium',379),('potatoes','protein',1.87),('potatoes','sat_fat',0.026),('potatoes','sodium',4),('potatoes','sugars',0.91),('potatoes','vitamin_a',0),('potatoes','vitamin_b12',0),('potatoes','vitamin_b6',0.299),('potatoes','vitamin_c',13),('potatoes','vitamin_d',0),('potatoes','vitamin_e',0.01),('potatoes','vitamin_k',2.2),('potatoes','zinc',0.3),('pumpkin','calcium',15),('pumpkin','carbs',4.9),('pumpkin','fat',0.07),('pumpkin','fiber',1.1),('pumpkin','folate',9),('pumpkin','iron',0.57),('pumpkin','kcal',20),('pumpkin','magnesium',9),('pumpkin','potassium',230),('pumpkin','protein',0.72),('pumpkin','sat_fat',0.037),('pumpkin','sodium',1),('pumpkin','sugars',2.08),('pumpkin','vitamin_a',288),('pumpkin','vitamin_b12',0),('pumpkin','vitamin_b6',0.044),('pumpkin','vitamin_c',4.7),('pumpkin','vitamin_d',0),('pumpkin','vitamin_e',0.8),('pumpkin','vitamin_k',0.8),('pumpkin','zinc',0.23),('pumpkin_seeds','calcium',46),('pumpkin_seeds','carbs',10.71),('pumpkin_seeds','fat',49.05),('pumpkin_seeds','fiber',6),('pumpkin_seeds','folate',58),('pumpkin_seeds','iron',8.82),('pumpkin_seeds','kcal',559),('pumpkin_seeds','magnesium',592),('pumpkin_seeds','potassium',809),('pumpkin_seeds','protein',30.23),('pumpkin_seeds','sat_fat',8.659),('pumpkin_seeds','sodium',7),('pumpkin_seeds','sugars',1.4),('pumpkin_seeds','vitamin_a',1),('pumpkin_seeds','vitamin_b12',0),('pumpkin_seeds','vitamin_b6',0.143),('pumpkin_seeds','vitamin_c',1.9),('pumpkin_seeds','vitamin_d',0),('pumpkin_seeds','vitamin_e',2.18),('pumpkin_seeds','vitamin_k',7.3),('pumpkin_seeds','zinc',7.81),('quinoa','calcium',17),('quinoa','carbs',21.3),('quinoa','fat',1.92),('quinoa','fiber',2.8),('quinoa','folate',42),('quinoa','iron',1.49),('quinoa','kcal',120),('quinoa','magnesium',64),('quinoa','potassium',172),('quinoa','protein',4.4),('quinoa','sat_fat',0.231),('quinoa','sodium',7),('quinoa','sugars',0.87),('quinoa','vitamin_a',0),('quinoa','vitamin_b12',0),('quinoa','vitamin_b6',0.123),('quinoa','vitamin_c',0),('quinoa','vitamin_d',0),('quinoa','vitamin_e',0.63),('quinoa','vitamin_k',0),('quinoa','zinc',1.09),('salmon','calcium',15),('salmon','carbs',0),('salmon','fat',12.35),('salmon','fiber',0),('salmon','folate',34),('salmon','iron',0.34),('salmon','kcal',206),('salmon','magnesium',30),('salmon','potassium',384),('salmon','protein',22.1),('salmon','sat_fat',2.397),('salmon','sodium',61),('salmon','sugars',0),('salmon','vitamin_a',69),('salmon','vitamin_b12',2.8),('salmon','vitamin_b6',0.647),('salmon','vitamin_c',3.7),('salmon','vitamin_d',13.1),('salmon','vitamin_e',1.14),('salmon','vitamin_k',0.1),('salmon','zinc',0.43),('sardines','calcium',382),('sardines','carbs',0),('sardines','fat',11.45),('sardines','fiber',0),('sardines','folate',10),('sardines','iron',2.92),('sardines','kcal',208),('sardines','magnesium',39),('sardines','potassium',397),('sardines','protein',24.62),('sardines','sat_fat',1.528),('sardines','sodium',307),('sardines','sugars',0),('sardines','vitamin_a',32),('sardines','vitamin_b12',8.94),('sardines','vitamin_b6',0.167),('sardines','vitamin_c',0),('sardines','vitamin_d',4.8),('sardines','vitamin_e',2.04),('sardines','vitamin_k',2.6),('sardines','zinc',1.31),('shrimp','calcium',70),('shrimp','carbs',0.2),('shrimp','fat',0.28),('shrimp','iron',0.51),('shrimp','kcal',99),('shrimp','magnesium',39),('shrimp','potassium',259),('shrimp','protein',23.98),('shrimp','sat_fat',0.056),('shrimp','sodium',111),('shrimp','zinc',1.64),('sorghum','calcium',13),('sorghum','carbs',72.09),('sorghum','fat',3.46),('sorghum','fiber',6.7),('sorghum','folate',20),('sorghum','iron',3.36),('sorghum','kcal',329),('sorghum','magnesium',165),('sorghum','potassium',363),('sorghum','protein',10.62),('sorghum','sat_fat',0.61),('sorghum','sodium',2),('sorghum','sugars',2.53),('sorghum','vitamin_a',0),('sorghum','vitamin_b12',0),('sorghum','vitamin_b6',0.443),('sorghum','vitamin_c',0),('sorghum','vitamin_d',0),('sorghum','vitamin_e',0.5),('sorghum','zinc',1.67),('soybeans','calcium',102),('soybeans','carbs',8.36),('soybeans','fat',8.97),('soybeans','fiber',6),('soybeans','folate',54),('soybeans','iron',5.14),('soybeans','kcal',172),('soybeans','magnesium',86),('soybeans','potassium',515),('soybeans','protein',18.21),('soybeans','sat_fat',1.297),('soybeans','sodium',1),('soybeans','sugars',3),('soybeans','vitamin_a',0),('soybeans','vitamin_b12',0),('soybeans','vitamin_b6',0.234),('soybeans','vitamin_c',1.7),('soybeans','vitamin_d',0),('soybeans','vitamin_e',0.35),('soybeans','vitamin_k',19.2),('soybeans','zinc',1.15),('soy_milk','calcium',25),('soy_milk','carbs',6.28),('soy_milk','fat',1.75),('soy_milk','fiber',0.6),('soy_milk','folate',18),('soy_milk','iron',0.64),('soy_milk','kcal',54),('soy_milk','magnesium',25),('soy_milk','potassium',118),('soy_milk','protein',3.27),('soy_milk','sat_fat',0.205),('soy_milk','sodium',51),('soy_milk','sugars',3.99),('soy_milk','vitamin_a',0),('soy_milk','vitamin_b12',0),('soy_milk','vitamin_b6',0.077),('soy_milk','vitamin_c',0),('soy_milk','vitamin_d',0),('soy_milk','vitamin_e',0.11),('soy_milk','vitamin_k',3),('soy_milk','zinc',0.12),('spinach','calcium',99),('spinach','carbs',3.63),('spinach','fat',0.39),('spinach','fiber',2.2),('spinach','folate',194),('spinach','iron',2.71),('spinach','kcal',23),('spinach','magnesium',79),('spinach','potassium',558),('spinach','protein',2.86),('spinach','sat_fat',0.063),('spinach','sodium',79),('spinach','sugars',0.42),('spinach','vitamin_a',469),('spinach','vitamin_b12',0),('spinach','vitamin_b6',0.195),('spinach','vitamin_c',28.1),('spinach','vitamin_d',0),('spinach','vitamin_e',2.03),('spinach','vitamin_k',482.9),('spinach','zinc',0.53),('strawberry','calcium',16),('strawberry','carbs',7.68),('strawberry','fat',0.3),('strawberry','fiber',2),('strawberry','folate',24),('strawberry','iron',0.41),('strawberry','kcal',32),('strawberry','magnesium',13),('strawberry','potassium',153),('strawberry','protein',0.67),('strawberry','sat_fat',0.015),('strawberry','sodium',1),('strawberry','sugars',4.89),('strawberry','vitamin_a',1),('strawberry','vitamin_b12',0),('strawberry','vitamin_b6',0.047),('strawberry','vitamin_c',58.8),('strawberry','vitamin_d',0),('strawberry','vitamin_e',0.29),('strawberry','vitamin_k',2.2),('strawberry','zinc',0.14),('sugar','calcium',1),('sugar','carbs',99.98),('sugar','fat',0),('sugar','fiber',0),('sugar','folate',0),('sugar','iron',0.05),('sugar','kcal',387),('sugar','magnesium',0),('sugar','potassium',2),('sugar','protein',0),('sugar','sat_fat',0),('sugar','sodium',1),('sugar','sugars',99.8),('sugar','vitamin_a',0),('sugar','vitamin_b12',0),('sugar','vitamin_b6',0),('sugar','vitamin_c',0),('sugar','vitamin_d',0),('sugar','vitamin_e',0),('sugar','vitamin_k',0),('sugar','zinc',0.01),('sunflower_seeds','calcium',78),('sunflower_seeds','carbs',20),('sunflower_seeds','fat',51.46),('sunflower_seeds','fiber',8.6),('sunflower_seeds','folate',227),('sunflower_seeds','iron',5.25),('sunflower_seeds','kcal',584),('sunflower_seeds','magnesium',325),('sunflower_seeds','potassium',645),('sunflower_seeds','protein',20.78),('sunflower_seeds','sat_fat',4.455),('sunflower_seeds','sodium',9),('sunflower_seeds','sugars',2.62),('sunflower_seeds','vitamin_a',3),('sunflower_seeds','vitamin_b12',0),('sunflower_seeds','vitamin_b6',1.345),('sunflower_seeds','vitamin_c',1.4),('sunflower_seeds','vitamin_d',0),('sunflower_seeds','vitamin_e',35.17),('sunflower_seeds','vitamin_k',0),('sunflower_seeds','zinc',5),('sweet_corn','calcium',3),('sweet_corn','carbs',20.98),('sweet_corn','fat',1.5),('sweet_corn','fiber',2.4),('sweet_corn','folate',23),('sweet_corn','iron',0.45),('sweet_corn','kcal',96),('sweet_corn','magnesium',26),('sweet_corn','potassium',218),('sweet_corn','protein',3.41),('sweet_corn','sat_fat',0.197),('sweet_corn','sodium',1),('sweet_corn','sugars',4.54),('sweet_corn','vitamin_a',13),('sweet_corn','vitamin_b12',0),('sweet_corn','vitamin_b6',0.139),('sweet_corn','vitamin_c',5.5),('sweet_corn','vitamin_d',0),('sweet_corn','vitamin_e',0.09),('sweet_corn','vitamin_k',0.4),('sweet_corn','zinc',0.62),('sweet_potato','calcium',27),('sweet_potato','carbs',17.72),('sweet_potato','fat',0.14),('sweet_potato','fiber',2.5),('sweet_potato','folate',6),('sweet_potato','iron',0.72),('sweet_potato','kcal',76),('sweet_potato','magnesium',18),('sweet_potato','potassium',230),('sweet_potato','protein',1.37),('sweet_potato','sat_fat',0.031),('sweet_potato','sodium',27),('sweet_potato','sugars',5.74),('sweet_potato','vitamin_a',787),('sweet_potato','vitamin_b12',0),('sweet_potato','vitamin_b6',0.165),('sweet_potato','vitamin_c',12.8),('sweet_potato','vitamin_d',0),('sweet_potato','vitamin_e',0.94),('sweet_potato','vitamin_k',2.1),('sweet_potato','zinc',0.2),('tilapia','calcium',14),('tilapia','carbs',0),('tilapia','fat',2.65),('tilapia','fiber',0),('tilapia','folate',6),('tilapia','iron',0.69),('tilapia','kcal',128),('tilapia','magnesium',34),('tilapia','potassium',380),('tilapia','protein',26.15),('tilapia','sat_fat',0.94),('tilapia','sodium',56),('tilapia','sugars',0),('tilapia','vitamin_a',0),('tilapia','vitamin_b12',1.86),('tilapia','vitamin_b6',0.123),('tilapia','vitamin_c',0),('tilapia','vitamin_d',3.7),('tilapia','vitamin_e',0.79),('tilapia','vitamin_k',0.9),('tilapia','zinc',0.41),('tomato','calcium',10),('tomato','carbs',3.89),('tomato','fat',0.2),('tomato','fiber',1.2),('tomato','folate',15),('tomato','iron',0.27),('tomato','kcal',18),('tomato','magnesium',11),('tomato','potassium',237),('tomato','protein',0.88),('tomato','sat_fat',0.028),('tomato','sodium',5),('tomato','sugars',2.63),('tomato','vitamin_a',42),('tomato','vitamin_b12',0),('tomato','vitamin_b6',0.08),('tomato','vitamin_c',13.7),('tomato','vitamin_d',0),('tomato','vitamin_e',0.54),('tomato','vitamin_k',7.9),('tomato','zinc',0.17),('tuna','calcium',11),('tuna','carbs',0),('tuna','fat',0.82),('tuna','fiber',0),('tuna','folate',4),('tuna','iron',1.53),('tuna','kcal',116),('tuna','magnesium',27),('tuna','potassium',237),('tuna','protein',25.51),('tuna','sat_fat',0.234),('tuna','sodium',50),('tuna','sugars',0),('tuna','vitamin_b12',2.99),('tuna','vitamin_b6',0.35),('tuna','vitamin_c',0),('tuna','zinc',0.77),('watermelon','calcium',7),('watermelon','carbs',7.55),('watermelon','fat',0.15),('watermelon','fiber',0.4),('watermelon','folate',3),('watermelon','iron',0.24),('watermelon','kcal',30),('watermelon','magnesium',10),('watermelon','potassium',112),('watermelon','protein',0.61),('watermelon','sat_fat',0.016),('watermelon','sodium',1),('watermelon','sugars',6.2),('watermelon','vitamin_a',28),('watermelon','vitamin_b12',0),('watermelon','vitamin_b6',0.045),('watermelon','vitamin_c',8.1),('watermelon','vitamin_d',0),('watermelon','vitamin_e',0.05),('watermelon','vitamin_k',0.1),('watermelon','zinc',0.1),('white_bread','calcium',144),('white_bread','carbs',49.42),('white_bread','fat',3.33),('white_bread','fiber',2.7),('white_bread','folate',111),('white_bread','iron',3.61),('white_bread','kcal',266),('white_bread','magnesium',23),('white_bread','potassium',126),('white_bread','protein',8.85),('white_bread','sat_fat',0.698),('white_bread','sodium',490),('white_bread','sugars',5.67),('white_bread','vitamin_a',0),('white_bread','vitamin_b12',0),('white_bread','vitamin_b6',0.087),('white_bread','vitamin_c',0),('white_bread','vitamin_d',0),('white_bread','vitamin_e',0.22),('white_bread','vitamin_k',0.2),('white_bread','zinc',0.74),('white_rice','calcium',10),('white_rice','carbs',28.17),('white_rice','fat',0.28),('white_rice','fiber',0.4),('white_rice','folate',58),('white_rice','iron',1.2),('white_rice','kcal',130),('white_rice','magnesium',12),('white_rice','potassium',35),('white_rice','protein',2.69),('white_rice','sat_fat',0.077),('white_rice','sodium',1),('white_rice','sugars',0.05),('white_rice','vitamin_a',0),('white_rice','vitamin_b12',0),('white_rice','vitamin_b6',0.093),('white_rice','vitamin_c',0),('white_rice','vitamin_d',0),('white_rice','vitamin_e',0.04),('white_rice','vitamin_k',0),('white_rice','zinc',0.49),('wholemeal_bread','calcium',161),('wholemeal_bread','carbs',42.71),('wholemeal_bread','fat',3.5),('wholemeal_bread','fiber',6),('wholemeal_bread','folate',42),('wholemeal_bread','iron',2.47),('wholemeal_bread','kcal',252),('wholemeal_bread','magnesium',75),('wholemeal_bread','potassium',254),('wholemeal_bread','protein',12.45),('wholemeal_bread','sat_fat',0.722),('wholemeal_bread','sodium',455),('wholemeal_bread','sugars',4.34),('wholemeal_bread','vitamin_a',0),('wholemeal_bread','vitamin_b12',0),('wholemeal_bread','vitamin_b6',0.215),('wholemeal_bread','vitamin_c',0),('wholemeal_bread','vitamin_d',0),('wholemeal_bread','vitamin_e',2.66),('wholemeal_bread','vitamin_k',7.8),('wholemeal_bread','zinc',1.77),('yam','calcium',14),('yam','carbs',27.48),('yam','fat',0.14),('yam','fiber',3.9),('yam','folate',16),('yam','iron',0.52),('yam','kcal',116),('yam','magnesium',18),('yam','potassium',670),('yam','protein',1.49),('yam','sat_fat',0.029),('yam','sodium',8),('yam','sugars',0.49),('yam','vitamin_a',6),('yam','vitamin_b12',0),('yam','vitamin_b6',0.228),('yam','vitamin_c',12.1),('yam','vitamin_d',0),('yam','vitamin_e',0.34),('yam','vitamin_k',2.3),('yam','zinc',0.2),('yogurt','calcium',121),('yogurt','carbs',4.66),('yogurt','fat',3.25),('yogurt','fiber',0),('yogurt','folate',7),('yogurt','iron',0.05),('yogurt','kcal',61),('yogurt','magnesium',12),('yogurt','potassium',155),('yogurt','protein',3.47),('yogurt','sat_fat',2.096),('yogurt','sodium',46),('yogurt','sugars',4.66),('yogurt','vitamin_a',27),('yogurt','vitamin_b12',0.37),('yogurt','vitamin_b6',0.032),('yogurt','vitamin_c',0.5),('yogurt','vitamin_d',0.1),('yogurt','vitamin_e',0.06),('yogurt','vitamin_k',0.2),('yogurt','zinc',0.59);
/*!40000 ALTER TABLE `food_nutrients` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `foods`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `foods` (
  `id` varchar(40) NOT NULL,
  `usda_ndb` varchar(8) NOT NULL,
  `name` varchar(80) NOT NULL,
  `usda_name` varchar(200) NOT NULL,
  `food_group` varchar(20) NOT NULL,
  `serving_g` double NOT NULL,
  `serving_label` varchar(80) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_foods_food_group` (`food_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `foods`
--
-- ORDER BY:  `id`

LOCK TABLES `foods` WRITE;
/*!40000 ALTER TABLE `foods` DISABLE KEYS */;
INSERT INTO `foods` VALUES ('almonds','12061','Almonds','Nuts, almonds','nuts',28.4,'1 oz (23 whole kernels)'),('amaranth','11004','Amaranth leaves (cooked)','Amaranth leaves, cooked, boiled, drained, without salt','vegetable',132,'1 cup'),('apple','09003','Apple (with skin)','Apples, raw, with skin','fruit',182,'1 medium (3\" dia)'),('avocado','09037','Avocado','Avocados, raw, all commercial varieties','fruit',100.5,'0.5 avocado'),('banana','09040','Banana','Bananas, raw','fruit',118,'1 medium (7\" to 7-7/8\" long)'),('beef','23568','Beef patty (broiled)','Beef, ground, 85% lean meat / 15% fat, patty, cooked, broiled','protein',85,'3 oz'),('beef_liver','13326','Beef liver (braised)','Beef, variety meats and by-products, liver, cooked, braised','protein',68,'1 slice'),('beetroot','11081','Beetroot (boiled)','Beets, cooked, boiled, drained','vegetable',85,'0.5 cup slices'),('bell_pepper','11821','Red bell pepper (raw)','Peppers, sweet, red, raw','vegetable',119,'1 medium (approx 2-3/4\" long, 2-1/2 dia.)'),('black_beans','16015','Black beans (boiled)','Beans, black, mature seeds, cooked, boiled, without salt','protein',172,'1 cup'),('broccoli','11090','Broccoli (raw)','Broccoli, raw','vegetable',91,'1 cup chopped'),('brown_rice','20037','Brown rice (cooked)','Rice, brown, long-grain, cooked','grain',202,'1 cup'),('burger','21107','Hamburger','Fast foods, hamburger; single, regular patty; plain','fast_food',78,'1 sandwich'),('butter','01001','Butter (salted)','Butter, salted','fat',14.2,'1 tbsp'),('cabbage','11110','Cabbage (cooked)','Cabbage, cooked, boiled, drained, without salt','vegetable',150,'1 cup, shredded'),('carrot','11124','Carrots (raw)','Carrots, raw','vegetable',61,'1 medium'),('cashews','12085','Cashew nuts','Nuts, cashew nuts, dry roasted, without salt added','nuts',28.4,'1 oz'),('cassava','11134','Cassava (raw weight)','Cassava, raw','starchy',103,'0.5 cup'),('cauliflower','11135','Cauliflower (raw)','Cauliflower, raw','vegetable',107,'1 cup chopped (1/2\" pieces)'),('cheese','01009','Cheddar cheese','Cheese, cheddar','dairy',28.4,'1 oz'),('chia','12006','Chia seeds','Seeds, chia seeds, dried','nuts',14.2,'0.5 oz'),('chicken','05064','Chicken breast (roasted)','Chicken, broilers or fryers, breast, meat only, cooked, roasted','protein',86,'0.5 breast, bone and skin removed'),('chickpeas','16057','Chickpeas (boiled)','Chickpeas (garbanzo beans, bengal gram), mature seeds, cooked, boiled, without salt','protein',164,'1 cup'),('cola','14148','Cola (regular)','Beverages, carbonated, cola, regular','sweet',368.4,'12 fl oz'),('cucumber','11205','Cucumber (raw)','Cucumber, with peel, raw','vegetable',104,'1 cup slices'),('dark_chocolate','19904','Dark chocolate (70-85%)','Chocolate, dark, 70-85% cacao solids','sweet',28.4,'1 oz'),('egg','01129','Eggs (boiled)','Egg, whole, cooked, hard-boiled','protein',100,'2 large'),('eggplant','11210','Eggplant (cooked)','Eggplant, cooked, boiled, drained, without salt','vegetable',99,'1 cup (1\" cubes)'),('fries','21138','French fries','Fast foods, potato, french fried in vegetable oil','fast_food',117,'1 serving medium'),('goat','17169','Goat meat (roasted)','Game meat, goat, cooked, roasted','protein',85,'3 oz'),('grapes','09132','Grapes','Grapes, red or green (European type, such as Thompson seedless), raw','fruit',75.5,'0.5 cup'),('green_peas','11305','Green peas (boiled)','Peas, green, cooked, boiled, drained, without salt','vegetable',80,'0.5 cup'),('guava','09139','Guava','Guavas, common, raw','fruit',55,'1 fruit, without refuse'),('honey','19296','Honey','Honey','sweet',21,'1 tbsp'),('kale','11234','Kale (cooked)','Kale, cooked, boiled, drained, without salt','vegetable',130,'1 cup, chopped'),('kidney_beans','16028','Kidney beans (boiled)','Beans, kidney, all types, mature seeds, cooked, boiled, without salt','protein',177,'1 cup'),('lemon','09150','Lemon','Lemons, raw, without peel','fruit',58,'1 fruit (2-1/8\" dia)'),('lentils','16070','Lentils (boiled)','Lentils, mature seeds, cooked, boiled, without salt','protein',198,'1 cup'),('lettuce','11251','Romaine lettuce (raw)','Lettuce, cos or romaine, raw','vegetable',94,'2 cup shredded'),('maize_flour','20320','Maize flour (dry, for ugali)','Cornmeal, whole-grain, white','grain',61,'0.5 cup'),('mango','09176','Mango','Mangos, raw','fruit',165,'1 cup pieces'),('milk','01077','Whole milk','Milk, whole, 3.25% milkfat, with added vitamin D','dairy',244,'1 cup'),('millet','20032','Millet (cooked)','Millet, cooked','grain',174,'1 cup'),('mushrooms','11260','Mushrooms (raw)','Mushrooms, white, raw','vegetable',70,'1 cup, pieces or slices'),('oats','20038','Oats (dry)','Oats','grain',51.5,'0.33 cup'),('okra','11279','Okra (cooked)','Okra, cooked, boiled, drained, without salt','vegetable',80,'0.5 cup slices'),('olive_oil','04053','Olive oil','Oil, olive, salad or cooking','fat',13.5,'1 tablespoon'),('onion','11282','Onion (raw)','Onions, raw','vegetable',70,'1 small'),('orange','09200','Orange','Oranges, raw, all commercial varieties','fruit',131,'1 fruit (2-5/8\" dia)'),('papaya','09226','Papaya','Papayas, raw','fruit',145,'1 cup 1\" pieces'),('passion_fruit','09231','Passion fruit','Passion-fruit, (granadilla), purple, raw','fruit',36,'2 fruit without refuse'),('pasta','20121','Pasta (cooked)','Pasta, cooked, enriched, without added salt','grain',124,'1 cup spaghetti not packed'),('peanuts','16390','Peanuts (dry-roasted)','Peanuts, all types, dry-roasted, without salt','nuts',28.4,'1 oz'),('peanut_butter','16398','Peanut butter','Peanut butter, smooth style, without salt','nuts',32,'2 tbsp'),('pear','09252','Pear','Pears, raw','fruit',178,'1 medium'),('pineapple','09266','Pineapple','Pineapple, raw, all varieties','fruit',165,'1 cup, chunks'),('pizza','21301','Cheese pizza (thin crust)','Fast Food, Pizza Chain, 14\" pizza, cheese topping, thin crust','fast_food',152,'2 slice'),('plantain','09278','Plantain (cooked)','Plantains, cooked','starchy',154,'1 cup slices'),('potatoes','11365','Potatoes (boiled)','Potatoes, boiled, cooked in skin, flesh, without salt','starchy',136,'1 potato (2-1/2\" dia, sphere)'),('pumpkin','11423','Pumpkin (cooked)','Pumpkin, cooked, boiled, drained, without salt','vegetable',245,'1 cup, mashed'),('pumpkin_seeds','12014','Pumpkin seeds','Seeds, pumpkin and squash seed kernels, dried','nuts',28.4,'1 oz'),('quinoa','20137','Quinoa (cooked)','Quinoa, cooked','grain',185,'1 cup'),('salmon','15237','Salmon (cooked)','Fish, salmon, Atlantic, farmed, cooked, dry heat','protein',85,'3 oz'),('sardines','15088','Sardines (canned)','Fish, sardine, Atlantic, canned in oil, drained solids with bone','protein',92,'1 can (3.75 oz)'),('shrimp','15271','Shrimp (cooked)','Crustaceans, shrimp, cooked (not previously frozen)','protein',85,'3 oz'),('sorghum','20067','Sorghum grain (dry)','Sorghum grain','grain',48,'0.25 cup'),('soybeans','16109','Soybeans (boiled)','Soybeans, mature cooked, boiled, without salt','protein',86,'0.5 cup'),('soy_milk','16120','Soy milk (unfortified)','Soymilk, original and vanilla, unfortified','protein',243,'1 cup'),('spinach','11457','Spinach (raw)','Spinach, raw','vegetable',60,'2 cup'),('strawberry','09316','Strawberries','Strawberries, raw','fruit',144,'1 cup, whole'),('sugar','19335','Sugar','Sugars, granulated','sweet',4.2,'1 tsp'),('sunflower_seeds','12036','Sunflower seeds','Seeds, sunflower seed kernels, dried','nuts',35,'0.25 cup'),('sweet_corn','11168','Sweet corn (boiled)','Corn, sweet, yellow, cooked, boiled, drained, without salt','vegetable',74.5,'0.5 cup cut'),('sweet_potato','11510','Sweet potato (boiled)','Sweet potato, cooked, boiled, without skin','starchy',151,'1 medium'),('tilapia','15262','Tilapia (cooked)','Fish, tilapia, cooked, dry heat','protein',87,'1 fillet'),('tomato','11529','Tomato (raw)','Tomatoes, red, ripe, raw, year round average','vegetable',123,'1 medium whole (2-3/5\" dia)'),('tuna','15184','Tuna (canned in water)','Fish, tuna, light, canned in water, without salt, drained solids','protein',85,'3 oz'),('watermelon','09326','Watermelon','Watermelon, raw','fruit',152,'1 cup, diced'),('white_bread','18069','White bread','Bread, white, commercially prepared (includes soft bread crumbs)','grain',58,'2 slice'),('white_rice','20045','White rice (cooked)','Rice, white, long-grain, regular, enriched, cooked','grain',158,'1 cup'),('wholemeal_bread','18075','Whole-wheat bread','Bread, whole-wheat, commercially prepared','grain',64,'2 slice'),('yam','11602','Yam (boiled)','Yam, cooked, boiled, drained, or baked, without salt','starchy',136,'1 cup, cubes'),('yogurt','01116','Plain yogurt','Yogurt, plain, whole milk, 8 grams protein per 8 ounce','dairy',170,'1 container (6 oz)');
/*!40000 ALTER TABLE `foods` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `meal_items`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `meal_items` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `meal_id` int(11) NOT NULL,
  `food_id` varchar(40) NOT NULL,
  `grams` double NOT NULL,
  `estimated` tinyint(1) NOT NULL,
  `certainty` double NOT NULL,
  PRIMARY KEY (`id`),
  KEY `food_id` (`food_id`),
  KEY `ix_meal_items_meal_id` (`meal_id`),
  CONSTRAINT `meal_items_ibfk_1` FOREIGN KEY (`meal_id`) REFERENCES `meals` (`id`) ON DELETE CASCADE,
  CONSTRAINT `meal_items_ibfk_2` FOREIGN KEY (`food_id`) REFERENCES `foods` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `meal_items`
--
-- ORDER BY:  `id`

LOCK TABLES `meal_items` WRITE;
/*!40000 ALTER TABLE `meal_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `meal_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `meals`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `meals` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `day` date NOT NULL,
  `meal_type` varchar(12) NOT NULL,
  `source` varchar(12) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `ix_meals_user_day` (`user_id`,`day`),
  CONSTRAINT `meals_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `meals`
--
-- ORDER BY:  `id`

LOCK TABLES `meals` WRITE;
/*!40000 ALTER TABLE `meals` DISABLE KEYS */;
/*!40000 ALTER TABLE `meals` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `nutrients`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `nutrients` (
  `id` varchar(20) NOT NULL,
  `name` varchar(60) NOT NULL,
  `unit` varchar(8) NOT NULL,
  `daily_value` double DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `nutrients`
--
-- ORDER BY:  `id`

LOCK TABLES `nutrients` WRITE;
/*!40000 ALTER TABLE `nutrients` DISABLE KEYS */;
INSERT INTO `nutrients` VALUES ('calcium','Calcium','mg',1300),('carbs','Carbohydrates','g',275),('fat','Fat','g',78),('fiber','Fiber','g',28),('folate','Folate','µg',400),('iron','Iron','mg',18),('kcal','Energy','kcal',2000),('magnesium','Magnesium','mg',420),('potassium','Potassium','mg',4700),('protein','Protein','g',50),('sat_fat','Saturated fat','g',20),('sodium','Sodium','mg',2300),('sugars','Total sugars','g',NULL),('vitamin_a','Vitamin A','µg',900),('vitamin_b12','Vitamin B12','µg',2.4),('vitamin_b6','Vitamin B6','mg',1.7),('vitamin_c','Vitamin C','mg',90),('vitamin_d','Vitamin D','µg',20),('vitamin_e','Vitamin E','mg',15),('vitamin_k','Vitamin K','µg',120),('zinc','Zinc','mg',11);
/*!40000 ALTER TABLE `nutrients` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pantry_items`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pantry_items` (
  `user_id` int(11) NOT NULL,
  `food_id` varchar(40) NOT NULL,
  PRIMARY KEY (`user_id`,`food_id`),
  KEY `food_id` (`food_id`),
  CONSTRAINT `pantry_items_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `pantry_items_ibfk_2` FOREIGN KEY (`food_id`) REFERENCES `foods` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pantry_items`
--
-- ORDER BY:  `user_id`,`food_id`

LOCK TABLES `pantry_items` WRITE;
/*!40000 ALTER TABLE `pantry_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `pantry_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `plan_meals`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `plan_meals` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `plan_id` int(11) NOT NULL,
  `meal_type` varchar(12) NOT NULL,
  `status` varchar(12) NOT NULL,
  `meal_id` int(11) DEFAULT NULL,
  `items` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`items`)),
  PRIMARY KEY (`id`),
  UNIQUE KEY `plan_id` (`plan_id`,`meal_type`),
  KEY `meal_id` (`meal_id`),
  KEY `ix_plan_meals_plan_id` (`plan_id`),
  CONSTRAINT `plan_meals_ibfk_1` FOREIGN KEY (`plan_id`) REFERENCES `plans` (`id`) ON DELETE CASCADE,
  CONSTRAINT `plan_meals_ibfk_2` FOREIGN KEY (`meal_id`) REFERENCES `meals` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `plan_meals`
--
-- ORDER BY:  `id`

LOCK TABLES `plan_meals` WRITE;
/*!40000 ALTER TABLE `plan_meals` DISABLE KEYS */;
/*!40000 ALTER TABLE `plan_meals` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `plans`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `plans` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `day` date NOT NULL,
  `goal` varchar(30) NOT NULL,
  `trace` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`trace`)),
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `ix_plans_user_id` (`user_id`),
  CONSTRAINT `plans_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `plans`
--
-- ORDER BY:  `id`

LOCK TABLES `plans` WRITE;
/*!40000 ALTER TABLE `plans` DISABLE KEYS */;
/*!40000 ALTER TABLE `plans` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `profiles`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `profiles` (
  `user_id` int(11) NOT NULL,
  `sex` varchar(10) DEFAULT NULL,
  `age` int(11) DEFAULT NULL,
  `height_cm` double DEFAULT NULL,
  `weight_kg` double DEFAULT NULL,
  `activity` varchar(20) NOT NULL,
  `goal` varchar(30) NOT NULL,
  `diet` varchar(20) NOT NULL,
  `avoid_tags` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`avoid_tags`)),
  `disliked_foods` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`disliked_foods`)),
  PRIMARY KEY (`user_id`),
  CONSTRAINT `profiles_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `profiles`
--
-- ORDER BY:  `user_id`

LOCK TABLES `profiles` WRITE;
/*!40000 ALTER TABLE `profiles` DISABLE KEYS */;
/*!40000 ALTER TABLE `profiles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(80) NOT NULL,
  `email` varchar(160) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `password_hash` varchar(200) NOT NULL,
  `token_version` int(11) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_users_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--
-- ORDER BY:  `id`

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed
