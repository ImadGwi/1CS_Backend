-- MySQL dump 10.13  Distrib 8.0.45, for Linux (x86_64)
--
-- Host: localhost    Database: pfe_db
-- ------------------------------------------------------
-- Server version	8.0.45

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admins`
--

DROP TABLE IF EXISTS `admins`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admins` (
  `id` int NOT NULL,
  `isSuperAdmin` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `admins_ibfk_1` FOREIGN KEY (`id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admins`
--

LOCK TABLES `admins` WRITE;
/*!40000 ALTER TABLE `admins` DISABLE KEYS */;
INSERT INTO `admins` VALUES (2,0);
/*!40000 ALTER TABLE `admins` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `alembic_version`
--

DROP TABLE IF EXISTS `alembic_version`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `alembic_version` (
  `version_num` varchar(32) NOT NULL,
  PRIMARY KEY (`version_num`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `alembic_version`
--

LOCK TABLES `alembic_version` WRITE;
/*!40000 ALTER TABLE `alembic_version` DISABLE KEYS */;
INSERT INTO `alembic_version` VALUES ('11d001b0a00c');
/*!40000 ALTER TABLE `alembic_version` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `companies`
--

DROP TABLE IF EXISTS `companies`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `companies` (
  `id` int NOT NULL,
  `companyName` varchar(255) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_companies_companyName` (`companyName`),
  CONSTRAINT `companies_ibfk_1` FOREIGN KEY (`id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `companies`
--

LOCK TABLES `companies` WRITE;
/*!40000 ALTER TABLE `companies` DISABLE KEYS */;
/*!40000 ALTER TABLE `companies` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `documents`
--

DROP TABLE IF EXISTS `documents`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `documents` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `content` varchar(255) DEFAULT NULL,
  `docType` varchar(20) NOT NULL,
  `url` varchar(255) NOT NULL,
  `senderId` int NOT NULL,
  `receiverId` int DEFAULT NULL,
  `groupId` int DEFAULT NULL,
  `extension` varchar(20) DEFAULT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `groupId` (`groupId`),
  KEY `receiverId` (`receiverId`),
  KEY `senderId` (`senderId`),
  KEY `ix_documents_id` (`id`),
  CONSTRAINT `documents_ibfk_1` FOREIGN KEY (`groupId`) REFERENCES `groups` (`id`),
  CONSTRAINT `documents_ibfk_2` FOREIGN KEY (`receiverId`) REFERENCES `users` (`id`),
  CONSTRAINT `documents_ibfk_3` FOREIGN KEY (`senderId`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `documents`
--

LOCK TABLES `documents` WRITE;
/*!40000 ALTER TABLE `documents` DISABLE KEYS */;
/*!40000 ALTER TABLE `documents` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `groups`
--

DROP TABLE IF EXISTS `groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `groups` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(60) NOT NULL,
  `leaderId` int NOT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `leaderId` (`leaderId`),
  KEY `ix_groups_id` (`id`),
  CONSTRAINT `groups_ibfk_1` FOREIGN KEY (`leaderId`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `groups`
--

LOCK TABLES `groups` WRITE;
/*!40000 ALTER TABLE `groups` DISABLE KEYS */;
INSERT INTO `groups` VALUES (1,'amine grp',3,'2026-03-26 01:00:08','2026-03-26 01:00:08'),(2,'imad grp2',12,'2026-03-26 01:06:24','2026-03-26 01:06:24'),(3,'imad grp2',11,'2026-03-26 01:07:55','2026-03-26 01:07:55'),(4,'sarah grp 4',4,'2026-03-26 11:41:31','2026-03-26 11:41:31');
/*!40000 ALTER TABLE `groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `hopes`
--

DROP TABLE IF EXISTS `hopes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `hopes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `topicId` int NOT NULL,
  `groupId` int NOT NULL,
  `order` int NOT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_hopes_groupId` (`groupId`),
  KEY `ix_hopes_id` (`id`),
  KEY `ix_hopes_topicId` (`topicId`),
  CONSTRAINT `hopes_ibfk_1` FOREIGN KEY (`groupId`) REFERENCES `groups` (`id`),
  CONSTRAINT `hopes_ibfk_2` FOREIGN KEY (`topicId`) REFERENCES `topics` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `hopes`
--

LOCK TABLES `hopes` WRITE;
/*!40000 ALTER TABLE `hopes` DISABLE KEYS */;
INSERT INTO `hopes` VALUES (1,10,2,1,'2026-03-26 15:23:17','2026-03-26 15:23:17'),(2,10,3,1,'2026-03-26 15:24:29','2026-03-26 15:24:29'),(3,11,3,4,'2026-03-26 15:25:26','2026-03-26 15:25:26'),(4,7,3,2,'2026-03-26 15:26:27','2026-03-26 15:26:27');
/*!40000 ALTER TABLE `hopes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `join_reqs`
--

DROP TABLE IF EXISTS `join_reqs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `join_reqs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `groupId` int NOT NULL,
  `studentId` int NOT NULL,
  `message` varchar(255) NOT NULL,
  `status` varchar(20) NOT NULL,
  `reqType` varchar(20) NOT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `groupId` (`groupId`),
  KEY `studentId` (`studentId`),
  KEY `ix_join_reqs_id` (`id`),
  CONSTRAINT `join_reqs_ibfk_1` FOREIGN KEY (`groupId`) REFERENCES `groups` (`id`),
  CONSTRAINT `join_reqs_ibfk_2` FOREIGN KEY (`studentId`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `join_reqs`
--

LOCK TABLES `join_reqs` WRITE;
/*!40000 ALTER TABLE `join_reqs` DISABLE KEYS */;
INSERT INTO `join_reqs` VALUES (1,3,7,'string','pending','invite','2026-03-26 00:08:49','2026-03-26 00:08:49'),(2,3,8,'string','accepted','invite','2026-03-26 00:09:07','2026-03-26 00:10:03');
/*!40000 ALTER TABLE `join_reqs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `managements`
--

DROP TABLE IF EXISTS `managements`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `managements` (
  `id` int NOT NULL AUTO_INCREMENT,
  `groupId` int NOT NULL,
  `topicId` int NOT NULL,
  `managerId` int DEFAULT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `groupId` (`groupId`),
  KEY `managerId` (`managerId`),
  KEY `topicId` (`topicId`),
  KEY `ix_managements_id` (`id`),
  CONSTRAINT `managements_ibfk_1` FOREIGN KEY (`groupId`) REFERENCES `groups` (`id`),
  CONSTRAINT `managements_ibfk_2` FOREIGN KEY (`managerId`) REFERENCES `teachers` (`id`),
  CONSTRAINT `managements_ibfk_3` FOREIGN KEY (`topicId`) REFERENCES `topics` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=279 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `managements`
--

LOCK TABLES `managements` WRITE;
/*!40000 ALTER TABLE `managements` DISABLE KEYS */;
/*!40000 ALTER TABLE `managements` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `otps`
--

DROP TABLE IF EXISTS `otps`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `otps` (
  `id` int NOT NULL AUTO_INCREMENT,
  `otp` varchar(10) NOT NULL,
  `hashed_otp` varchar(255) NOT NULL,
  `user` int NOT NULL,
  `essays` int NOT NULL,
  `purpose` varchar(50) NOT NULL,
  `isUsed` tinyint(1) NOT NULL,
  `expiresAt` datetime NOT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `user` (`user`),
  KEY `ix_otps_id` (`id`),
  CONSTRAINT `otps_ibfk_1` FOREIGN KEY (`user`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `otps`
--

LOCK TABLES `otps` WRITE;
/*!40000 ALTER TABLE `otps` DISABLE KEYS */;
/*!40000 ALTER TABLE `otps` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `students`
--

DROP TABLE IF EXISTS `students`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `students` (
  `id` int NOT NULL,
  `studentId` varchar(30) NOT NULL,
  `promo` int NOT NULL,
  `avgNote` float DEFAULT NULL,
  `groupId` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_students_studentId` (`studentId`),
  KEY `groupId` (`groupId`),
  CONSTRAINT `students_ibfk_1` FOREIGN KEY (`groupId`) REFERENCES `groups` (`id`) ON DELETE SET NULL,
  CONSTRAINT `students_ibfk_2` FOREIGN KEY (`id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `students`
--

LOCK TABLES `students` WRITE;
/*!40000 ALTER TABLE `students` DISABLE KEYS */;
INSERT INTO `students` VALUES (3,'S001',2026,15.2,1),(4,'S002',2026,14.8,4),(5,'S003',2026,13.9,NULL),(6,'S004',2026,16.1,NULL),(7,'S005',2026,12.7,NULL),(8,'S006',2026,15.9,3),(9,'S007',2026,14.3,NULL),(10,'S008',2026,13.5,NULL),(11,'S009',2026,11.8,3),(12,'S010',2026,17,2),(13,'S011',2026,14,NULL),(14,'S012',2026,15.6,NULL),(15,'S013',2026,13.2,NULL),(16,'S014',2026,14.5,NULL),(17,'S015',2026,13,NULL),(18,'S016',2026,12.5,NULL);
/*!40000 ALTER TABLE `students` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `super_admins`
--

DROP TABLE IF EXISTS `super_admins`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `super_admins` (
  `id` int NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `super_admins_ibfk_1` FOREIGN KEY (`id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `super_admins`
--

LOCK TABLES `super_admins` WRITE;
/*!40000 ALTER TABLE `super_admins` DISABLE KEYS */;
INSERT INTO `super_admins` VALUES (1);
/*!40000 ALTER TABLE `super_admins` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `teachers`
--

DROP TABLE IF EXISTS `teachers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `teachers` (
  `id` int NOT NULL,
  `rate` float NOT NULL,
  `totalAssignedProjects` int NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `teachers_ibfk_1` FOREIGN KEY (`id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `teachers`
--

LOCK TABLES `teachers` WRITE;
/*!40000 ALTER TABLE `teachers` DISABLE KEYS */;
INSERT INTO `teachers` VALUES (19,10,0),(20,10,0),(21,10,0),(22,10,0),(23,10,0),(24,10,0),(25,10,0),(26,10,0);
/*!40000 ALTER TABLE `teachers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `topic_tag`
--

DROP TABLE IF EXISTS `topic_tag`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `topic_tag` (
  `id` int NOT NULL AUTO_INCREMENT,
  `label` varchar(100) NOT NULL,
  `type` enum('KEYWORD','SPECIALITY','TECHNOLOGY') NOT NULL,
  `topic_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `topic_id` (`topic_id`),
  KEY `ix_topic_tag_id` (`id`),
  KEY `ix_topic_tag_label` (`label`),
  CONSTRAINT `topic_tag_ibfk_1` FOREIGN KEY (`topic_id`) REFERENCES `topics` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `topic_tag`
--

LOCK TABLES `topic_tag` WRITE;
/*!40000 ALTER TABLE `topic_tag` DISABLE KEYS */;
INSERT INTO `topic_tag` VALUES (1,'AI','SPECIALITY',1),(2,'Machine Learning','SPECIALITY',1),(3,'AI','SPECIALITY',2),(4,'Machine Learning','SPECIALITY',2),(5,'AI','SPECIALITY',3),(6,'Machine Learning','SPECIALITY',3),(7,'AI','SPECIALITY',4),(8,'Machine Learning','SPECIALITY',4),(9,'AI','SPECIALITY',5),(10,'Machine Learning','SPECIALITY',5),(11,'AI','SPECIALITY',6),(12,'Machine Learning','SPECIALITY',6),(13,'AI','SPECIALITY',7),(14,'Machine Learning','SPECIALITY',7),(15,'AI','SPECIALITY',8),(16,'Machine Learning','SPECIALITY',8),(17,'AI','SPECIALITY',9),(18,'Machine Learning','SPECIALITY',9),(19,'AI','SPECIALITY',10),(20,'networking','SPECIALITY',10),(21,'AI','SPECIALITY',11),(22,'networking','SPECIALITY',11);
/*!40000 ALTER TABLE `topic_tag` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `topics`
--

DROP TABLE IF EXISTS `topics`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `topics` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `description` text NOT NULL,
  `isStartUp` tinyint(1) NOT NULL,
  `docUrl` varchar(255) DEFAULT NULL,
  `status` enum('PENDING','APPROVED','REJECTED','CLOSED') NOT NULL,
  `reservedGroup` int DEFAULT NULL,
  `maxGroupNumber` int NOT NULL,
  `actualGroupNumber` int NOT NULL,
  `createdBy` int NOT NULL,
  `decisionBy` int DEFAULT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  `manager` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `createdBy` (`createdBy`),
  KEY `decisionBy` (`decisionBy`),
  KEY `reservedGroup` (`reservedGroup`),
  KEY `ix_topics_id` (`id`),
  KEY `ix_topics_title` (`title`),
  KEY `manager` (`manager`),
  CONSTRAINT `topics_ibfk_1` FOREIGN KEY (`createdBy`) REFERENCES `users` (`id`),
  CONSTRAINT `topics_ibfk_2` FOREIGN KEY (`decisionBy`) REFERENCES `admins` (`id`),
  CONSTRAINT `topics_ibfk_3` FOREIGN KEY (`reservedGroup`) REFERENCES `groups` (`id`),
  CONSTRAINT `topics_ibfk_4` FOREIGN KEY (`manager`) REFERENCES `teachers` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `topics`
--

LOCK TABLES `topics` WRITE;
/*!40000 ALTER TABLE `topics` DISABLE KEYS */;
INSERT INTO `topics` VALUES (1,'topic1','test random attach',0,'string','APPROVED',NULL,1,0,25,2,'2026-03-26 01:02:26','2026-03-26 01:02:26',25),(2,'topic1','test random attach',0,'string','APPROVED',NULL,1,0,25,2,'2026-03-26 01:02:28','2026-03-26 01:02:28',25),(3,'topic1','test random attach',0,'string','APPROVED',NULL,1,0,25,2,'2026-03-26 01:02:29','2026-03-26 01:02:29',25),(4,'topic1','test random attach',0,'string','APPROVED',NULL,1,0,25,2,'2026-03-26 01:02:30','2026-03-26 01:02:30',25),(5,'topic2','test random attach',0,'string','APPROVED',NULL,1,0,25,2,'2026-03-26 01:03:36','2026-03-26 01:03:36',25),(6,'topic2','test random attach',0,'string','APPROVED',NULL,1,0,25,2,'2026-03-26 01:03:37','2026-03-26 01:03:37',25),(7,'topic22','test random attach',0,'string','APPROVED',NULL,1,0,26,2,'2026-03-26 01:21:05','2026-03-26 01:21:05',26),(8,'topic212','test random attach',0,'string','APPROVED',NULL,1,0,26,2,'2026-03-26 01:22:23','2026-03-26 01:22:23',26),(9,'topic2192','test random attach',0,'string','APPROVED',NULL,1,0,26,2,'2026-03-26 01:22:25','2026-03-26 01:22:25',26),(10,'topic2192','test random attach',0,'string','APPROVED',NULL,4,0,26,2,'2026-03-26 01:22:39','2026-03-26 01:22:39',26),(11,'topic2192','test random attach',0,'string','APPROVED',NULL,1,0,26,2,'2026-03-26 01:22:41','2026-03-26 01:22:41',26);
/*!40000 ALTER TABLE `topics` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `fullName` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `email` varchar(255) NOT NULL,
  `birthDate` date DEFAULT NULL,
  `isActive` tinyint(1) NOT NULL,
  `role` varchar(50) NOT NULL,
  `createdBy` int DEFAULT NULL,
  `lastSeen` datetime NOT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `createdBy` (`createdBy`),
  KEY `ix_users_email` (`email`),
  KEY `ix_users_id` (`id`),
  CONSTRAINT `users_ibfk_1` FOREIGN KEY (`createdBy`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'string','$argon2id$v=19$m=65536,t=3,p=4$/3gwO60nstP3ZY53t8Dq7Q$jR8HJ1PGiINR+DYZo4ZS3LaMZtgtobQTjLl9ENtE8Aw','user@example.com','2026-03-25',1,'super_admin',NULL,'2026-03-25 23:52:20','2026-03-25 23:52:20','2026-03-25 23:52:20'),(2,'imad admin','$argon2id$v=19$m=65536,t=3,p=4$vclFLYHMbZDpjf0ZsywvjQ$2zflaX4dq+RYFZ+HyJ6Ot617W2rFDoz/Cv5hKnUDAWw','admin@example.com','2026-03-09',1,'admin',1,'2026-03-25 23:52:41','2026-03-25 23:52:41','2026-03-25 23:52:41'),(3,'Amine Benali','$argon2id$v=19$m=65536,t=3,p=4$wiyygKvk4ROhSp8CjfhtoQ$bQY7H/a3PIRTB5tsw5vYk1enXLnhvZvIFBBC5Z82zaE','amine.benali@school.dz','2001-04-12',1,'student',2,'2026-03-25 23:54:24','2026-03-25 23:54:24','2026-03-25 23:54:24'),(4,'Sarah Mansouri','$argon2id$v=19$m=65536,t=3,p=4$/mbxEnBVn3hArzFCBkH0qw$BA4z8ena+LheZvXS85H5h8KdMlIDbB2DGK02LYmRSPY','sarah.mansouri@school.dz','2000-09-23',1,'student',2,'2026-03-25 23:54:24','2026-03-25 23:54:24','2026-03-25 23:54:24'),(5,'Yacine Ferhat','$argon2id$v=19$m=65536,t=3,p=4$2XSLMnRZ7HylOo+EmPQXhA$CTtf30gH9yqMk97w3BYnX3iIlwbVmPB3w0RExHPC+sk','yacine.ferhat@school.dz','2002-01-17',1,'student',2,'2026-03-25 23:54:24','2026-03-25 23:54:24','2026-03-25 23:54:24'),(6,'Ines Bouzid','$argon2id$v=19$m=65536,t=3,p=4$6sRt0srzp4GIpWECPgQ6yg$Q4X4oQP7qNQMTOY4qzykGZa5k7K8ftRTAbdG6FcNHa0','ines.bouzid@school.dz','2001-06-30',1,'student',2,'2026-03-25 23:54:24','2026-03-25 23:54:24','2026-03-25 23:54:24'),(7,'Rayane Kaci','$argon2id$v=19$m=65536,t=3,p=4$UuDKEswVaj4XgAMYQjZhww$2GujBXUq0o9jN6N9cW+vbHuO0bH3YKa3acou+BPTGk8','rayane.kaci@school.dz','1999-12-05',1,'student',2,'2026-03-25 23:54:24','2026-03-25 23:54:24','2026-03-25 23:54:24'),(8,'Lina Zerrouki','$argon2id$v=19$m=65536,t=3,p=4$/5cuBcfeFfE16Y31Ks4zAg$dtkNl63TWlRtxF5uj0NJ4X7FP3wcWPzuc+1mn0X7PwI','lina.zerrouki@school.dz','2000-03-11',1,'student',2,'2026-03-25 23:54:24','2026-03-25 23:54:24','2026-03-25 23:54:24'),(9,'Mehdi Belhadj','$argon2id$v=19$m=65536,t=3,p=4$dIPDNEi357M7khvyW3303g$ZciRQbomALUG1CVF6XWwkYRPwJj/dQvBHccxdklsxcI','mehdi.belhadj@school.dz','2001-08-19',1,'student',2,'2026-03-25 23:54:25','2026-03-25 23:54:25','2026-03-25 23:54:25'),(10,'Aya Guendouz','$argon2id$v=19$m=65536,t=3,p=4$PhJkdYEYV0J8rNge2NAwBw$P3DOaYS34t06VyG+l/fE5S3ZBFK7CbYMw+3jbX3V3qY','aya.guendouz@school.dz','2002-05-25',1,'student',2,'2026-03-25 23:54:25','2026-03-25 23:54:25','2026-03-25 23:54:25'),(11,'Karim Ouali','$argon2id$v=19$m=65536,t=3,p=4$dawU56m2aJx0VdvbNWzWNw$16gsjpbgzDKtq7zgTnVxHtAl+zV4mRWDXpuPSnjTAag','karim2.ouali@school.dz','2000-10-14',1,'student',2,'2026-03-25 23:54:25','2026-03-25 23:54:25','2026-03-25 23:54:25'),(12,'Nour Belabbes','$argon2id$v=19$m=65536,t=3,p=4$KL4HxXflJAnZL5andHXm7g$adCD4oD7E+kRJfE+SabLuctT9ebpwJ3QCJGS/xZwS2Y','nour.belabbes@school.dz','2001-02-09',1,'student',2,'2026-03-25 23:54:25','2026-03-25 23:54:25','2026-03-25 23:54:25'),(13,'Walid Rezag','$argon2id$v=19$m=65536,t=3,p=4$56q5wMTE7Ruv0zEpmIFC7A$DHxcahi7sdryt5LmcGznXu5XbHeg7DOT64b5svZkJsQ','walid.rezag@school.dz','2002-07-07',1,'student',2,'2026-03-25 23:54:25','2026-03-25 23:54:25','2026-03-25 23:54:25'),(14,'Asma Belkhir','$argon2id$v=19$m=65536,t=3,p=4$UlVu+HEu7Cg0wPc51dU64Q$RyWfijabiKkHmKHQIoA+tD0YbLQxDGv2G1hn+daP8Zo','asma.belkhir@school.dz','2001-03-29',1,'student',2,'2026-03-25 23:54:25','2026-03-25 23:54:25','2026-03-25 23:54:25'),(15,'Omar Bensaci','$argon2id$v=19$m=65536,t=3,p=4$FucafHZhmVWz0BNOxWKlOQ$f0wR3KM7EBADskTxJjPIPG2S7QL90R1BveIacuekP7U','omar.bensaci@school.dz','2000-12-19',1,'student',2,'2026-03-25 23:54:25','2026-03-25 23:54:25','2026-03-25 23:54:25'),(16,'Zakaria Bouchama','$argon2id$v=19$m=65536,t=3,p=4$X+7r5XgcEeNLpXUMagrI4w$K1DK/i5OMIBYkMFXqrCCA7wvrCI2zQl0baNkDCI10Rc','zakaria.bouchama@school.dz','2001-05-14',1,'student',2,'2026-03-25 23:54:26','2026-03-25 23:54:26','2026-03-25 23:54:26'),(17,'Kenza Mahfoudi','$argon2id$v=19$m=65536,t=3,p=4$pdcahZsdRYJPmDXJYDQQgw$G7YfG0BxKpJhI0AziDP+3KuN6DTGouvmanjDUyhwXNk','kenza.mahfoudi@school.dz','2002-11-02',1,'student',2,'2026-03-25 23:54:26','2026-03-25 23:54:26','2026-03-25 23:54:26'),(18,'Fares Saidi','$argon2id$v=19$m=65536,t=3,p=4$XRYpUJbkLxwE4QC9l1/xEg$ujfDY8DCGXakq2YdwVpoBTc18t9H+bAjd2+Je22kMBY','fares.saidi@school.dz','2000-01-20',1,'student',2,'2026-03-25 23:54:26','2026-03-25 23:54:26','2026-03-25 23:54:26'),(19,'Bilal Haddad','$argon2id$v=19$m=65536,t=3,p=4$y3yzYGtik/1SDs9WYFXTHg$z7LsBaNU6v4wgvetwu8NkonIwcw4wCh9RhbKdp+MXc0','bilal.haddad@school.dz','1984-07-18',1,'teacher',2,'2026-03-25 23:54:26','2026-03-25 23:54:26','2026-03-25 23:54:26'),(20,'Fatima Benabid','$argon2id$v=19$m=65536,t=3,p=4$7WkgAq4BBTBM6799FQBSiw$TFYjh2GV1BR/sZ8GQYaDRbuZtU+tgjE3Uxw734eWZQk','fatima.benabid@school.dz','1979-11-03',1,'teacher',2,'2026-03-25 23:54:26','2026-03-25 23:54:26','2026-03-25 23:54:26'),(21,'Adel Cheurfa','$argon2id$v=19$m=65536,t=3,p=4$rmqglXoJTOUTlMsCEXAdGQ$2YRsd5jabqb9+qK3zyNDjN99A5omiIcGkh2huuySrQY','adel.cheurfa@school.dz','1988-01-27',1,'teacher',2,'2026-03-25 23:54:26','2026-03-25 23:54:26','2026-03-25 23:54:26'),(22,'Nadia Meziane','$argon2id$v=19$m=65536,t=3,p=4$z2bkVmYPWHySERK2R5qa1A$1cw1aeR2aUa3U9YPYdQIXe1SMz0PopmXi9jsDOMu2Hc','nadia.meziane@school.dz','1982-09-12',1,'teacher',2,'2026-03-25 23:54:26','2026-03-25 23:54:26','2026-03-25 23:54:26'),(23,'Samir Touati','$argon2id$v=19$m=65536,t=3,p=4$B7jmsi8RAz43soSBznQpXA$8EA5Azj8kPGJYFLdNo/6I5juR2m1PokuoMJUg3y4ivc','samir.touati@school.dz','1975-04-21',1,'teacher',2,'2026-03-25 23:54:27','2026-03-25 23:54:27','2026-03-25 23:54:27'),(24,'Imad Med','$argon2id$v=19$m=65536,t=3,p=4$AjZfX/IwbTGO6bQqok1wpw$whws1f0NyzVTXnIk42fQd0FCj+wfAeqPggserMHArOE','imad.med@school.dz','1986-02-28',1,'teacher',2,'2026-03-25 23:54:27','2026-03-25 23:54:27','2026-03-25 23:54:27'),(25,'Youssef Ghazaoui','$argon2id$v=19$m=65536,t=3,p=4$Q+6FmH6mt+M/nba+BvB2/Q$vkUm7Kd+9MShfHJUE0kWg0KJlxveHvDDtZior++H8T4','youssef.ghazaoui@school.dz','1980-05-15',1,'teacher',2,'2026-03-25 23:54:27','2026-03-25 23:54:27','2026-03-25 23:54:27'),(26,'Selma Djebbar','$argon2id$v=19$m=65536,t=3,p=4$im2xWRfQzvWH9AYWRTObHg$MWrM440cCwMVl3k/YKv92yAhs9aZUHLwmDzAhJm1ATo','selma.djebbar@school.dz','1985-12-10',1,'teacher',2,'2026-03-25 23:54:27','2026-03-25 23:54:27','2026-03-25 23:54:27');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `years`
--

DROP TABLE IF EXISTS `years`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `years` (
  `id` int NOT NULL AUTO_INCREMENT,
  `year` int NOT NULL,
  `maxGroupNumber` int NOT NULL,
  `maxStartUpNumber` int NOT NULL,
  `isStartUpAllowed` tinyint(1) NOT NULL,
  `createdAt` datetime NOT NULL,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `year` (`year`),
  KEY `ix_years_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `years`
--

LOCK TABLES `years` WRITE;
/*!40000 ALTER TABLE `years` DISABLE KEYS */;
/*!40000 ALTER TABLE `years` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-03-26 16:31:44
