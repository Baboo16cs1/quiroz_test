-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: db
-- Generation Time: Dec 16, 2025 at 10:40 PM
-- Server version: 10.11.15-MariaDB-ubu2204
-- PHP Version: 8.3.26

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `boilerplate`
--

-- --------------------------------------------------------

--
-- Table structure for table `auth_group`
--

CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL,
  `name` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `auth_group_permissions`
--

CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `auth_permission`
--

CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `auth_permission`
--

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
(1, 'Can add log entry', 1, 'add_logentry'),
(2, 'Can change log entry', 1, 'change_logentry'),
(3, 'Can delete log entry', 1, 'delete_logentry'),
(4, 'Can view log entry', 1, 'view_logentry'),
(5, 'Can add permission', 2, 'add_permission'),
(6, 'Can change permission', 2, 'change_permission'),
(7, 'Can delete permission', 2, 'delete_permission'),
(8, 'Can view permission', 2, 'view_permission'),
(9, 'Can add group', 3, 'add_group'),
(10, 'Can change group', 3, 'change_group'),
(11, 'Can delete group', 3, 'delete_group'),
(12, 'Can view group', 3, 'view_group'),
(13, 'Can add content type', 4, 'add_contenttype'),
(14, 'Can change content type', 4, 'change_contenttype'),
(15, 'Can delete content type', 4, 'delete_contenttype'),
(16, 'Can view content type', 4, 'view_contenttype'),
(17, 'Can add session', 5, 'add_session'),
(18, 'Can change session', 5, 'change_session'),
(19, 'Can delete session', 5, 'delete_session'),
(20, 'Can view session', 5, 'view_session'),
(21, 'Can add user', 6, 'add_user'),
(22, 'Can change user', 6, 'change_user'),
(23, 'Can delete user', 6, 'delete_user'),
(24, 'Can view user', 6, 'view_user'),
(25, 'Can add CMS', 7, 'add_cms'),
(26, 'Can change CMS', 7, 'change_cms'),
(27, 'Can delete CMS', 7, 'delete_cms'),
(28, 'Can view CMS', 7, 'view_cms'),
(29, 'Can add Site Configuration', 8, 'add_siteconfiguration'),
(30, 'Can change Site Configuration', 8, 'change_siteconfiguration'),
(31, 'Can delete Site Configuration', 8, 'delete_siteconfiguration'),
(32, 'Can view Site Configuration', 8, 'view_siteconfiguration'),
(33, 'Can add page', 9, 'add_page'),
(34, 'Can change page', 9, 'change_page'),
(35, 'Can delete page', 9, 'delete_page'),
(36, 'Can view page', 9, 'view_page'),
(37, 'Can add cms component', 10, 'add_cmscomponent'),
(38, 'Can change cms component', 10, 'change_cmscomponent'),
(39, 'Can delete cms component', 10, 'delete_cmscomponent'),
(40, 'Can view cms component', 10, 'view_cmscomponent'),
(41, 'Can add Site Configuration', 11, 'add_siteconfiguration'),
(42, 'Can change Site Configuration', 11, 'change_siteconfiguration'),
(43, 'Can delete Site Configuration', 11, 'delete_siteconfiguration'),
(44, 'Can view Site Configuration', 11, 'view_siteconfiguration'),
(45, 'Can add Category', 12, 'add_category'),
(46, 'Can change Category', 12, 'change_category'),
(47, 'Can delete Category', 12, 'delete_category'),
(48, 'Can view Category', 12, 'view_category'),
(49, 'Can add Product', 13, 'add_product'),
(50, 'Can change Product', 13, 'change_product'),
(51, 'Can delete Product', 13, 'delete_product'),
(52, 'Can view Product', 13, 'view_product'),
(53, 'Can add password reset token', 14, 'add_passwordresettoken'),
(54, 'Can change password reset token', 14, 'change_passwordresettoken'),
(55, 'Can delete password reset token', 14, 'delete_passwordresettoken'),
(56, 'Can view password reset token', 14, 'view_passwordresettoken'),
(57, 'Can add profile', 15, 'add_profile'),
(58, 'Can change profile', 15, 'change_profile'),
(59, 'Can delete profile', 15, 'delete_profile'),
(60, 'Can view profile', 15, 'view_profile'),
(61, 'Can add Inquiry', 16, 'add_inquiry'),
(62, 'Can change Inquiry', 16, 'change_inquiry'),
(63, 'Can delete Inquiry', 16, 'delete_inquiry'),
(64, 'Can view Inquiry', 16, 'view_inquiry'),
(65, 'Can add history entry', 17, 'add_historyentry'),
(66, 'Can change history entry', 17, 'change_historyentry'),
(67, 'Can delete history entry', 17, 'delete_historyentry'),
(68, 'Can view history entry', 17, 'view_historyentry'),
(69, 'Can add private_chat', 18, 'add_private_chat'),
(70, 'Can change private_chat', 18, 'change_private_chat'),
(71, 'Can delete private_chat', 18, 'delete_private_chat'),
(72, 'Can view private_chat', 18, 'view_private_chat'),
(73, 'Can add order', 19, 'add_order'),
(74, 'Can change order', 19, 'change_order'),
(75, 'Can delete order', 19, 'delete_order'),
(76, 'Can view order', 19, 'view_order'),
(77, 'Can add Order Item', 20, 'add_orderitem'),
(78, 'Can change Order Item', 20, 'change_orderitem'),
(79, 'Can delete Order Item', 20, 'delete_orderitem'),
(80, 'Can view Order Item', 20, 'view_orderitem');

-- --------------------------------------------------------

--
-- Table structure for table `chat_private_chat`
--

CREATE TABLE `chat_private_chat` (
  `id` bigint(20) NOT NULL,
  `message` longtext NOT NULL,
  `timestamp` datetime(6) NOT NULL,
  `is_read` tinyint(1) NOT NULL,
  `receiver_id` bigint(20) NOT NULL,
  `sender_id` bigint(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cms_cmscomponent`
--

CREATE TABLE `cms_cmscomponent` (
  `id` bigint(20) NOT NULL,
  `type` varchar(50) NOT NULL,
  `text_editor` longtext DEFAULT NULL,
  `textarea` longtext DEFAULT NULL,
  `image` varchar(100) DEFAULT NULL,
  `video_url` varchar(200) DEFAULT NULL,
  `file` varchar(100) DEFAULT NULL,
  `page_id` bigint(20) DEFAULT NULL,
  `detail` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `cms_cmscomponent`
--

INSERT INTO `cms_cmscomponent` (`id`, `type`, `text_editor`, `textarea`, `image`, `video_url`, `file`, `page_id`, `detail`) VALUES
(1, 'text_editor', '<p>test</p>', '', '', NULL, '', 3, 'main banner');

-- --------------------------------------------------------

--
-- Table structure for table `cms_page`
--

CREATE TABLE `cms_page` (
  `id` bigint(20) NOT NULL,
  `title` varchar(200) NOT NULL,
  `slug` varchar(50) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `cms_page`
--

INSERT INTO `cms_page` (`id`, `title`, `slug`, `created_at`, `updated_at`) VALUES
(3, 'Home Dummy', 'home-dummy', '2025-01-06 06:18:07.275464', '2025-01-06 06:18:07.275533');

-- --------------------------------------------------------

--
-- Table structure for table `debug_toolbar_historyentry`
--

CREATE TABLE `debug_toolbar_historyentry` (
  `request_id` char(32) NOT NULL,
  `data` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`data`)),
  `created_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `django_admin_log`
--

CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) UNSIGNED NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `django_admin_log`
--

INSERT INTO `django_admin_log` (`id`, `action_time`, `object_id`, `object_repr`, `action_flag`, `change_message`, `content_type_id`, `user_id`) VALUES
(1, '2024-12-25 23:25:28.062925', '1', 'SiteConfiguration object (1)', 1, '[{\"added\": {}}]', 8, 1),
(2, '2024-12-25 23:26:00.549221', '1', 'SiteConfiguration object (1)', 2, '[{\"changed\": {\"fields\": [\"Site contact\"]}}]', 8, 1),
(3, '2024-12-26 00:38:59.884506', '1', 'Prime Cuts - HAHAH', 2, '[{\"changed\": {\"fields\": [\"Site name\"]}}]', 8, 1),
(4, '2024-12-26 00:39:12.266818', '1', 'Prime Cuts', 2, '[{\"changed\": {\"fields\": [\"Site name\"]}}]', 8, 1),
(5, '2024-12-26 00:47:35.702865', '1', 'Prime Cuts - HAHAH', 2, '[{\"changed\": {\"fields\": [\"Site name\"]}}]', 8, 1),
(6, '2024-12-26 00:48:13.409004', '1', 'Prime Cuts', 2, '[{\"changed\": {\"fields\": [\"Site name\"]}}]', 8, 1),
(7, '2024-12-26 01:02:04.240626', '1', 'Prime Cuts', 2, '[{\"changed\": {\"fields\": [\"Site copyright\"]}}]', 8, 1),
(8, '2025-01-01 23:04:44.887738', '1', 'asd', 1, '[{\"added\": {}}]', 7, 1),
(9, '2025-01-01 23:16:53.558999', '1', 'asd', 2, '[{\"changed\": {\"fields\": [\"Text\"]}}]', 7, 1),
(10, '2025-01-01 23:48:59.962841', '1', 'asd', 2, '[{\"changed\": {\"fields\": [\"Page\"]}}]', 7, 1),
(11, '2025-01-06 05:29:08.035340', '1', 'Home', 1, '[{\"added\": {}}]', 9, 1),
(12, '2025-01-06 05:30:02.892353', '1', 'Home - textarea', 1, '[{\"added\": {}}]', 10, 1),
(13, '2025-01-06 05:34:24.097223', '2', 'About', 1, '[{\"added\": {}}]', 9, 1),
(14, '2025-01-06 05:34:46.251286', '2', 'About - textarea', 1, '[{\"added\": {}}]', 10, 1),
(15, '2025-01-06 05:36:38.005870', '2', 'About - text_editor', 2, '[{\"changed\": {\"fields\": [\"Type\", \"Text editor\"]}}]', 10, 1),
(16, '2025-01-06 06:16:59.653893', '1', 'Home', 3, '', 9, 1),
(17, '2025-01-06 06:17:19.959859', '2', 'About', 3, '', 9, 1),
(18, '2025-01-06 06:18:07.277350', '3', 'Home Dummy', 1, '[{\"added\": {}}]', 9, 1),
(19, '2025-01-06 06:18:56.965524', '1', 'Home Dummy - text_editor', 1, '[{\"added\": {}}]', 10, 1),
(20, '2025-01-06 06:20:39.361081', '1', 'Prime Cuts', 1, '[{\"added\": {}}]', 11, 1),
(21, '2025-01-17 04:10:58.660928', '1', 'test', 1, '[{\"added\": {}}]', 12, 1),
(22, '2025-01-17 04:11:18.170669', '1', 'test', 3, '', 12, 1),
(23, '2025-01-17 06:41:53.679622', '2', 'Test Cat', 1, '[{\"added\": {}}]', 12, 1),
(24, '2025-01-17 06:42:33.509997', '1', 'Test Pr', 1, '[{\"added\": {}}]', 13, 1),
(25, '2025-01-17 06:45:25.062614', '3', 'Test Cat 2', 1, '[{\"added\": {}}]', 12, 1),
(26, '2025-01-17 06:45:52.716541', '2', 'Test Pr 2', 1, '[{\"added\": {}}]', 13, 1),
(27, '2025-01-17 06:48:02.557660', '2', 'Test Pr 2', 2, '[{\"changed\": {\"fields\": [\"Status\"]}}]', 13, 1),
(28, '2025-01-17 06:48:43.349677', '2', 'Test Pr 2', 2, '[{\"changed\": {\"fields\": [\"Status\"]}}]', 13, 1),
(29, '2025-03-05 20:50:59.195331', '14', 'mark.developer50@gmail.com', 2, '[{\"changed\": {\"fields\": [\"Password\"]}}]', 6, 1),
(30, '2025-04-16 19:57:50.838499', '1', 'admin@admin.com', 2, '[{\"changed\": {\"name\": \"profile\", \"object\": \"admin@admin.com\", \"fields\": [\"Profile picture\"]}}]', 6, 1),
(31, '2025-09-18 21:09:44.985066', '1', 'asdasd zxczxczxc', 2, '[]', 6, 1),
(32, '2025-09-18 21:45:50.146993', '17', 'asd asd', 3, '', 6, 1),
(33, '2025-09-18 21:48:50.576363', '1', 'StarterKit - Custom Team', 2, '[{\"changed\": {\"fields\": [\"Site name\", \"Site copyright\"]}}]', 11, 1),
(34, '2025-09-18 22:02:09.284941', '1', 'None None', 2, '[{\"changed\": {\"fields\": [\"First name\", \"Last name\"]}}]', 6, 1),
(35, '2025-09-18 22:10:07.639798', '1', 'admin@admin.com', 2, '[{\"changed\": {\"fields\": [\"Staff status\", \"Superuser status\"]}}]', 6, 1),
(36, '2025-11-21 23:21:23.908313', '1', 'Order object (1)', 1, '[{\"added\": {}}]', 19, 1),
(37, '2025-11-21 23:26:05.978385', '1', 'Order object (1)', 2, '[]', 19, 1),
(38, '2025-11-21 23:28:11.356190', '1', 'Order object (1)', 2, '[{\"changed\": {\"fields\": [\"Product\"]}}]', 19, 1),
(39, '2025-11-21 23:28:17.699480', '1', 'Order object (1)', 3, '', 19, 1),
(40, '2025-11-21 23:28:25.980283', '2', 'Order object (2)', 1, '[{\"added\": {}}]', 19, 1),
(41, '2025-11-21 23:28:48.587644', '1', 'admin@admin.com', 2, '[{\"changed\": {\"fields\": [\"First name\", \"Last name\"]}}]', 6, 1),
(42, '2025-11-21 23:30:23.207799', '2', 'Order object (2)', 2, '[]', 19, 1),
(43, '2025-11-21 23:30:32.255686', '1', 'admin@admin.com', 2, '[{\"changed\": {\"fields\": [\"Last name\"]}}]', 6, 1),
(44, '2025-11-21 23:30:36.014611', '2', 'Order object (2)', 2, '[]', 19, 1),
(45, '2025-11-21 23:30:45.024572', '2', 'Order object (2)', 2, '[{\"changed\": {\"fields\": [\"Order name\"]}}]', 19, 1),
(46, '2025-11-21 23:30:48.833972', '2', 'Order object (2)', 2, '[]', 19, 1),
(47, '2025-11-21 23:30:58.491534', '2', 'Order object (2)', 3, '', 19, 1),
(48, '2025-11-21 23:35:21.245875', '3', 'Order object (3)', 1, '[{\"added\": {}}]', 19, 1),
(49, '2025-11-21 23:36:37.798825', '3', 'Order object (3)', 2, '[]', 19, 1),
(50, '2025-11-21 23:37:06.580006', '3', 'Order object (3)', 2, '[{\"added\": {\"name\": \"Order Item\", \"object\": \"SEO / SMM 2 Websites (2 Years) x 15\"}}]', 19, 1),
(51, '2025-11-21 23:47:33.210661', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order tax\"]}}]', 19, 1),
(52, '2025-11-21 23:47:43.700852', '3', 'Order object (3)', 2, '[]', 19, 1),
(53, '2025-11-22 00:18:47.970747', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order billing address\", \"Order billing city\", \"Order billing state\", \"Order shipping address\", \"Order shipping city\", \"Order shipping state\"]}}]', 19, 1),
(54, '2025-11-22 00:18:51.823564', '3', 'Order object (3)', 2, '[]', 19, 1),
(55, '2025-11-22 01:23:04.697281', '1', 'Test Pr', 2, '[{\"changed\": {\"fields\": [\"Product image\"]}}]', 13, 1),
(56, '2025-11-22 01:23:41.977519', '3', 'Order object (3)', 2, '[{\"added\": {\"name\": \"Order Item\", \"object\": \"Web Services x 1\"}}]', 19, 1),
(57, '2025-11-22 01:24:27.170460', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Product\"]}}]', 19, 1),
(58, '2025-11-22 01:24:36.713445', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Product\"]}}]', 19, 1),
(59, '2025-11-22 01:24:54.971828', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order name\"]}}]', 19, 1),
(60, '2025-11-22 01:27:55.822569', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order notes\"]}}]', 19, 1),
(61, '2025-11-22 01:28:02.455955', '3', 'Order object (3)', 2, '[]', 19, 1),
(62, '2025-11-22 01:32:45.260583', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order status\", \"Order payment status\"]}}]', 19, 1),
(63, '2025-11-22 01:37:39.378309', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(64, '2025-11-22 01:39:34.673705', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(65, '2025-11-22 01:41:35.537503', '1', 'StarterKit', 2, '[{\"changed\": {\"fields\": [\"Logo\"]}}]', 11, 1),
(66, '2025-11-22 01:45:55.510331', '1', 'StarterKit', 2, '[{\"changed\": {\"fields\": [\"Logo\"]}}]', 11, 1),
(67, '2025-11-22 01:54:35.267229', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(68, '2025-11-22 02:08:38.068001', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order notes\"]}}]', 19, 1),
(69, '2025-11-22 02:36:50.232476', '3', 'Order object (3)', 2, '[]', 19, 1),
(70, '2025-11-22 02:42:57.207088', '4', 'Order object (4)', 1, '[{\"added\": {}}]', 19, 1),
(71, '2025-11-22 02:43:14.330116', '4', 'Order object (4)', 3, '', 19, 1),
(72, '2025-11-22 02:45:15.331853', '1', 'StarterKit', 2, '[{\"changed\": {\"fields\": [\"Logo\"]}}]', 11, 1),
(73, '2025-11-22 02:46:57.700555', '1', 'StarterKit', 2, '[{\"changed\": {\"fields\": [\"Logo\"]}}]', 11, 1),
(74, '2025-11-24 15:12:11.265311', '3', 'Order object (3)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(75, '2025-11-24 15:17:09.001558', '5', 'Order object (5)', 1, '[{\"added\": {}}]', 19, 1),
(76, '2025-11-24 15:19:43.100010', '6', 'Order object (6)', 1, '[{\"added\": {}}]', 19, 1),
(77, '2025-11-24 15:20:15.086616', '7', 'Order object (7)', 1, '[{\"added\": {}}]', 19, 1),
(78, '2025-11-24 15:21:03.670274', '8', 'Order object (8)', 1, '[{\"added\": {}}]', 19, 1),
(79, '2025-11-24 15:40:52.184584', '8', 'Order object (8)', 3, '', 19, 1),
(80, '2025-11-24 15:40:52.184627', '7', 'Order object (7)', 3, '', 19, 1),
(81, '2025-11-24 15:40:52.184685', '6', 'Order object (6)', 3, '', 19, 1),
(82, '2025-11-24 15:40:52.184706', '5', 'Order object (5)', 3, '', 19, 1),
(83, '2025-11-24 15:40:52.184744', '3', 'Order object (3)', 3, '', 19, 1),
(84, '2025-11-24 15:41:18.006098', '9', 'Order object (9)', 1, '[{\"added\": {}}]', 19, 1),
(85, '2025-11-24 15:43:28.872704', '10', 'Order object (10)', 1, '[{\"added\": {}}]', 19, 1),
(86, '2025-11-24 15:44:07.437654', '9', 'Order object (9)', 2, '[{\"added\": {\"name\": \"Order Item\", \"object\": \"SEO / SMM 2 Websites (2 Years) x 3\"}}, {\"added\": {\"name\": \"Order Item\", \"object\": \"Web Services x 1\"}}]', 19, 1),
(87, '2025-11-24 15:44:27.219606', '9', 'Order object (9)', 2, '[{\"changed\": {\"fields\": [\"Order tax\"]}}]', 19, 1),
(88, '2025-11-24 15:45:15.810699', '9', 'Order object (9)', 2, '[{\"changed\": {\"fields\": [\"Order phone\", \"Order notes\", \"Order status\", \"Order payment status\", \"Due date\"]}}]', 19, 1),
(89, '2025-11-24 15:46:30.254296', '10', 'Order object (10)', 2, '[{\"changed\": {\"fields\": [\"Order phone\", \"Order notes\", \"Order status\", \"Order payment status\"]}}, {\"added\": {\"name\": \"Order Item\", \"object\": \"SEO Websites (1 Years) x 1\"}}, {\"added\": {\"name\": \"Order Item\", \"object\": \"Auto Mobile x 1\"}}]', 19, 1),
(90, '2025-11-24 15:46:53.252677', '10', 'Order object (10)', 2, '[{\"changed\": {\"fields\": [\"Order tax\", \"Due date\"]}}]', 19, 1),
(91, '2025-11-24 15:54:58.736195', '10', 'Order object (10)', 2, '[{\"changed\": {\"fields\": [\"Order status\", \"Order payment status\"]}}]', 19, 1),
(92, '2025-11-24 15:55:41.474210', '9', 'Order object (9)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(93, '2025-11-24 15:55:52.134622', '10', 'Order object (10)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(94, '2025-11-24 15:56:02.373551', '9', 'Order object (9)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(95, '2025-11-24 15:56:12.472829', '10', 'Order object (10)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(96, '2025-11-24 15:56:23.012760', '9', 'Order object (9)', 2, '[{\"changed\": {\"fields\": [\"Order payment status\"]}}]', 19, 1),
(97, '2025-11-24 15:56:39.058472', '10', 'Order object (10)', 2, '[{\"changed\": {\"fields\": [\"Order status\", \"Order payment status\"]}}]', 19, 1),
(98, '2025-11-24 15:59:31.961376', '1', 'Test Pr', 2, '[{\"changed\": {\"fields\": [\"Product image\"]}}]', 13, 1),
(99, '2025-11-24 16:01:17.190811', '1', 'Test Pr', 2, '[{\"changed\": {\"fields\": [\"Product image\"]}}]', 13, 1),
(100, '2025-11-24 16:11:50.207767', '10', 'Order object (10)', 3, '', 19, 1),
(101, '2025-11-24 16:11:50.207809', '9', 'Order object (9)', 3, '', 19, 1),
(102, '2025-11-24 16:30:10.992978', '1', 'admin@admin.com', 2, '[{\"changed\": {\"fields\": [\"Last name\"]}}]', 6, 1),
(103, '2025-11-24 16:41:01.419660', '11', 'Order object (11)', 1, '[{\"added\": {}}]', 19, 1),
(104, '2025-11-24 16:42:12.535623', '11', 'Order object (11)', 2, '[{\"changed\": {\"fields\": [\"Order notes\", \"Order status\", \"Order payment status\"]}}, {\"added\": {\"name\": \"Order Item\", \"object\": \"SEO / SMM 2 Websites (2 Years) x 1\"}}]', 19, 1),
(105, '2025-11-24 16:44:28.311278', '12', 'Order object (12)', 1, '[{\"added\": {}}, {\"added\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 5\"}}, {\"added\": {\"name\": \"Order Item\", \"object\": \"Web Services x 1\"}}, {\"added\": {\"name\": \"Order Item\", \"object\": \"Security / SMM 2 Websites (2 Years) x 1\"}}]', 19, 1),
(106, '2025-11-24 16:51:47.749738', '11', 'Order object (11)', 2, '[{\"changed\": {\"fields\": [\"Order tax\", \"Due date\"]}}]', 19, 1),
(107, '2025-12-16 22:12:35.971547', '12', 'Order object (12)', 2, '[{\"changed\": {\"fields\": [\"Client\", \"Order tax\"]}}, {\"changed\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 5\", \"fields\": [\"Product\"]}}, {\"changed\": {\"name\": \"Order Item\", \"object\": \"Security / SMM 2 Websites (2 Years) x 1\", \"fields\": [\"Product\"]}}, {\"deleted\": {\"name\": \"Order Item\", \"object\": \"Web Services x 1\"}}]', 19, 1),
(108, '2025-12-16 22:12:47.019416', '12', 'Order object (12)', 2, '[{\"changed\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 5\", \"fields\": [\"Product\"]}}, {\"changed\": {\"name\": \"Order Item\", \"object\": \"Security / SMM 2 Websites (2 Years) x 1\", \"fields\": [\"Product\"]}}]', 19, 1),
(109, '2025-12-16 22:14:44.208771', '12', 'Order object (12)', 2, '[{\"changed\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 5\", \"fields\": [\"Product\"]}}]', 19, 1),
(110, '2025-12-16 22:15:05.618380', '12', 'Order object (12)', 2, '[{\"changed\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 1\", \"fields\": [\"Quantity\"]}}]', 19, 1),
(111, '2025-12-16 22:15:16.912276', '12', 'Order object (12)', 2, '[{\"changed\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 1\", \"fields\": [\"Quantity\"]}}]', 19, 1),
(112, '2025-12-16 22:28:30.282167', '12', 'Order object (12)', 2, '[{\"changed\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 1\", \"fields\": [\"Quantity\"]}}]', 19, 1),
(113, '2025-12-16 22:28:46.873446', '12', 'Order object (12)', 2, '[{\"changed\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 2\", \"fields\": [\"Quantity\"]}}]', 19, 1),
(114, '2025-12-16 22:35:21.035085', '12', 'Order object (12)', 2, '[{\"changed\": {\"name\": \"Order Item\", \"object\": \"Brand Testing x 7\", \"fields\": [\"Quantity\"]}}]', 19, 1),
(115, '2025-12-16 22:36:50.522002', '1', 'StarterKit', 2, '[{\"changed\": {\"fields\": [\"Logo\"]}}]', 11, 1);

-- --------------------------------------------------------

--
-- Table structure for table `django_content_type`
--

CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `django_content_type`
--

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
(1, 'admin', 'logentry'),
(3, 'auth', 'group'),
(2, 'auth', 'permission'),
(18, 'chat', 'private_chat'),
(10, 'cms', 'cmscomponent'),
(9, 'cms', 'page'),
(4, 'contenttypes', 'contenttype'),
(17, 'debug_toolbar', 'historyentry'),
(12, 'ecom', 'category'),
(13, 'ecom', 'product'),
(7, 'front_main', 'cms'),
(8, 'front_main', 'siteconfiguration'),
(16, 'inquiry', 'inquiry'),
(19, 'order', 'order'),
(20, 'order', 'orderitem'),
(5, 'sessions', 'session'),
(11, 'site_configuration', 'siteconfiguration'),
(14, 'userauth', 'passwordresettoken'),
(15, 'userauth', 'profile'),
(6, 'userauth', 'user');

-- --------------------------------------------------------

--
-- Table structure for table `django_migrations`
--

CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `django_migrations`
--

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
(1, 'contenttypes', '0001_initial', '2024-12-24 22:00:49.907295'),
(2, 'contenttypes', '0002_remove_content_type_name', '2024-12-24 22:00:49.953382'),
(3, 'auth', '0001_initial', '2024-12-24 22:00:50.090346'),
(4, 'auth', '0002_alter_permission_name_max_length', '2024-12-24 22:00:50.125282'),
(5, 'auth', '0003_alter_user_email_max_length', '2024-12-24 22:00:50.132771'),
(6, 'auth', '0004_alter_user_username_opts', '2024-12-24 22:00:50.141552'),
(7, 'auth', '0005_alter_user_last_login_null', '2024-12-24 22:00:50.149633'),
(8, 'auth', '0006_require_contenttypes_0002', '2024-12-24 22:00:50.152193'),
(9, 'auth', '0007_alter_validators_add_error_messages', '2024-12-24 22:00:50.166538'),
(10, 'auth', '0008_alter_user_username_max_length', '2024-12-24 22:00:50.174867'),
(11, 'auth', '0009_alter_user_last_name_max_length', '2024-12-24 22:00:50.187203'),
(12, 'auth', '0010_alter_group_name_max_length', '2024-12-24 22:00:50.200428'),
(13, 'auth', '0011_update_proxy_permissions', '2024-12-24 22:00:50.208467'),
(14, 'auth', '0012_alter_user_first_name_max_length', '2024-12-24 22:00:50.216419'),
(15, 'userauth', '0001_initial', '2024-12-24 22:00:50.392625'),
(16, 'admin', '0001_initial', '2024-12-24 22:00:50.462104'),
(17, 'admin', '0002_logentry_remove_auto_add', '2024-12-24 22:00:50.472435'),
(18, 'admin', '0003_logentry_add_action_flag_choices', '2024-12-24 22:00:50.482676'),
(19, 'sessions', '0001_initial', '2024-12-24 22:00:50.542393'),
(20, 'front_main', '0001_initial', '2024-12-25 23:09:27.152398'),
(21, 'front_main', '0002_alter_siteconfiguration_site_copyright_and_more', '2024-12-25 23:32:37.239574'),
(22, 'front_main', '0003_alter_cms_content', '2025-01-01 23:01:03.219452'),
(23, 'front_main', '0004_cms_page_alter_cms_content', '2025-01-01 23:48:24.632489'),
(24, 'front_main', '0005_delete_cms', '2025-01-04 01:16:41.606922'),
(25, 'cms', '0001_initial', '2025-01-06 05:05:07.694035'),
(26, 'front_main', '0006_delete_siteconfiguration', '2025-01-06 05:05:07.706159'),
(27, 'site_configuration', '0001_initial', '2025-01-06 05:05:07.737553'),
(28, 'cms', '0002_remove_page_description_cmscomponent_detail', '2025-01-06 05:26:15.655326'),
(29, 'cms', '0003_alter_cmscomponent_options_alter_cmscomponent_detail', '2025-01-09 05:54:42.062975'),
(30, 'ecom', '0001_initial', '2025-01-17 03:16:34.488930'),
(31, 'ecom', '0002_alter_category_slug_alter_product_slug', '2025-01-17 03:30:28.944712'),
(32, 'ecom', '0003_alter_category_slug_alter_product_slug', '2025-01-17 03:33:19.479159'),
(33, 'ecom', '0004_alter_category_image', '2025-01-17 04:22:13.207563'),
(34, 'ecom', '0005_alter_product_image', '2025-01-17 06:23:49.939601'),
(35, 'ecom', '0006_product_product_image', '2025-01-17 06:28:38.291593'),
(36, 'ecom', '0007_remove_category_image_remove_product_image_and_more', '2025-01-17 06:30:02.354028'),
(37, 'ecom', '0008_remove_category_description_and_more', '2025-01-17 06:39:16.457073'),
(38, 'userauth', '0002_remove_user_bio_user_user_role_alter_user_username_and_more', '2025-03-05 21:07:17.730476'),
(39, 'inquiry', '0001_initial', '2025-03-27 03:27:36.470472'),
(40, 'inquiry', '0002_alter_inquiry_message_alter_inquiry_name', '2025-03-27 03:27:36.507324'),
(41, 'inquiry', '0003_alter_inquiry_options_inquiry_venue', '2025-03-27 03:27:36.570915'),
(42, 'userauth', '0003_remove_user_user_role_user_status', '2025-04-17 23:28:44.014219'),
(43, 'userauth', '0004_remove_user_status', '2025-04-17 23:28:44.028582'),
(44, 'userauth', '0005_profile_country', '2025-04-17 23:28:44.045496'),
(45, 'userauth', '0006_profile_state', '2025-04-18 01:53:10.633007'),
(46, 'cms', '0004_alter_cmscomponent_options_remove_cmscomponent_order', '2025-09-04 07:13:37.706634'),
(47, 'debug_toolbar', '0001_initial', '2025-09-04 07:13:37.782916'),
(48, 'chat', '0001_initial', '2025-09-11 20:09:40.017338'),
(49, 'userauth', '0007_profile_is_online', '2025-09-11 20:09:40.057768'),
(50, 'userauth', '0008_alter_user_managers_remove_user_username_and_more', '2025-09-18 21:17:53.524574'),
(51, 'inquiry', '0004_alter_inquiry_phone', '2025-09-18 23:37:17.281004'),
(52, 'order', '0001_initial', '2025-11-21 23:11:23.855078'),
(53, 'order', '0002_alter_order_order_name', '2025-11-21 23:30:07.870989'),
(54, 'order', '0003_alter_order_client_alter_order_order_billing_address_and_more', '2025-11-21 23:34:24.129467'),
(55, 'order', '0004_alter_order_order_tax_alter_order_order_total', '2025-11-21 23:41:44.647476'),
(56, 'order', '0005_order_order_notes', '2025-11-22 01:26:06.328210'),
(57, 'order', '0006_alter_order_order_subtotal_alter_order_order_total', '2025-11-22 02:42:52.873932'),
(58, 'order', '0007_remove_order_product_orderitem_product', '2025-12-16 19:24:40.387333'),
(59, 'order', '0008_remove_orderitem_amount_remove_orderitem_rate_and_more', '2025-12-16 21:53:05.288695'),
(60, 'order', '0009_alter_orderitem_product', '2025-12-16 22:14:27.257339');

-- --------------------------------------------------------

--
-- Table structure for table `django_session`
--

CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `django_session`
--

INSERT INTO `django_session` (`session_key`, `session_data`, `expire_date`) VALUES
('10ikwybzn7hfgcdx7g43fypws3r0aut4', '.eJxVjEEOgyAURO_CuiEg4Mcuu_cM5AOfYttAIrpqenc1cWF3k3lv5sscrkt2a6PZTZHdmWS3a-cxvKkcIL6wPCsPtSzz5Pmh8JM2PtZIn8fp_h1kbHlfoxXC636QnZfGKiFNooBG0Z49JQWWgCSAVYE0ghEiqk4PaIFSrwHYbwPGjTca:1tQYfM:knDWiZZRohl3Pk5UzuyZ6gR9v1V8a0Y-UEV0kjKTxeE', '2025-01-08 21:11:40.845314'),
('2zny1tf5ayflj32cedvloqe4p8hmczfo', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1uu4Sq:YWbs0UiwoXVpiZ7uLGKaJV09ztCcyWbiKSCqd_okdGI', '2025-09-18 07:33:00.311350'),
('4za3apr8hqsupf69ugdtybehvgzwh7n2', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1uwrzS:_W131kqeIxBvk8JKS88jVZDeh4veNIWPFDfEsN2BA6U', '2025-09-26 00:50:14.960954'),
('5j2tuyrm67a3vf6k9j9pf1bxqrr50v5i', 'eyJjYXJ0Ijp7fX0:1tpwsB:SCEk2nm4qtisD1xdipvzDu5p3lLXR5h30M6LHQ9omvU', '2025-03-19 22:05:51.902292'),
('67xnhgeungh0yg2x6hezpgmv9stnluy6', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1u5qEd:VtoxkMzUrL0V_qiL_FY_BBSuAeNkx_39Or4ZtUrch2U', '2025-05-02 18:14:43.248519'),
('6fkuhihzx1t1gatcc3az3aptlcf4an6s', '.eJxVjEEOgyAURO_CuiEg4Mcuu_cM5AOfYttAIrpqenc1cWF3k3lv5sscrkt2a6PZTZHdmWS3a-cxvKkcIL6wPCsPtSzz5Pmh8JM2PtZIn8fp_h1kbHlfoxXC636QnZfGKiFNooBG0Z49JQWWgCSAVYE0ghEiqk4PaIFSrwHYbwPGjTca:1tTp38:vCWSCxZghprqVATpOfRPDinVsc-R3MBGS-lViAW2rls', '2025-01-17 21:17:42.062240'),
('6pw51egytltqh1g4z9fn8tmahe13mg92', '.eJxVjMEOgyAQRP9lzw0BARc99t5vMAus1baBRPBk_Pdq4sXbZN6b2SDQUqHf9gcMtNZpWAsvwxyhBwW3zlP4cjpB_FB6ZxFyqsvsxamIixbxypF_z8u9HUxUpmNNTkpv2k41XlmnpbIjB7Kaj-x51OgYWSE6HdgQWimjbkxHDnlsDSLsfw3gOmY:1tpvhM:4LPfBfHUaE4YqvUnGU8urjHq8ZT3TMBtlculSqhaO4I', '2025-03-19 20:50:36.488092'),
('8b2tl4outec8l7pn6l8tpdatvzd7ph8g', '.eJxVjMEOgyAQRP9lzw0BARc99t5vMAus1baBRPBk_Pdq4sXbZN6b2SDQUqHf9gcMtNZpWAsvwxyhBwW3zlP4cjpB_FB6ZxFyqsvsxamIixbxypF_z8u9HUxUpmNNTkpv2k41XlmnpbIjB7Kaj-x51OgYWSE6HdgQWimjbkxHDnlsDSLsfw3gOmY:1txIgY:tatMexBntAKGWlpSOsXepJRwq78uHRPr3_DXScZzGU4', '2025-04-09 04:48:14.538728'),
('aj34eqnixsrxba4keuz7w9cv8n76hs59', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1vNZn2:iXz1ZxoITmIGyhuz37Ss9RjGIjQQCfkMz5qGkVHz1qU', '2025-12-08 16:51:48.552910'),
('cfpx7aqoock2yq32b22blvuqt1fhe5lz', 'eyJjYXJ0Ijp7fX0:1u5pZe:l5CTHDA3YWN1xCbapapoCnN_y-Q5NJ6pL6I89EYRpqs', '2025-05-02 17:32:22.801863'),
('ds3zkp3la9x253938vi764xdco7gen9h', '.eJxVjMEOgyAQRP-Fc0NERMBj7_0Gs8suxbaBRPRk_Pdq4qHN3GbevE2MsC5pXCvP40RiEErcfjuE8OZ8DvSC_CwylLzME8oTkdda5aMQf-4X-ydIUNPxttE13mvfgm17xGid7hhJxSM9KzS6Q3IG2LK2rIhD9B3F3hkF3HhzSAPMixi2ff8CKHo7mA:1u4rb7:NdeRgf12FrB6fQSH_uEVVMALIpU5cCHniI3-lmvYpxM', '2025-04-30 01:29:53.174624'),
('g24bx5cj4vtw9uqsm6wi0irl2eon87rj', '.eJxVjDEOgzAQBP9ydWRhjLFNmT5vQHe-c0wSgYShQvw9INGg7XZmd4OI8wLdtj-gx3XJ_Vpk7geGDjTcOsL4lfEE_MHxPak4jcs8kDoVddGiXhPL73m5t4OMJR9rl3wVggk1urolSs6bRoh1OtKKJmsaYm9RnBgnmiWm0HBqvdUoVbCw_wEt_DuY:1u4v9j:x141NB3KdY0zzTwT_JEaj64kvxQRo0QjhsFNhB34Psw', '2025-04-30 05:17:51.777022'),
('gczimd6ars01qbadbpklbyvwazvk080p', '.eJxVjEEOgyAURO_CuiEg4EeX3fcM5gOfYttggrgy3r2YuGh3k5k3b2cTbjVN20plmgMbmWS3386hf1M-h_DC_Fy4X3Its-Mnwq915Y8l0Od-sX-ChGtqb7RCON0PsnPSWCWkieTRKGrZUVRgCUgCWOVJIxghgur0gBYo9hqgST2Wysb9OL78Wzpm:1txIin:yVmv63xnZ0ILSK381WviNxxOskuKNTYfdd6Auk5jgp0', '2025-04-09 04:50:33.652932'),
('gjoisvmdmonalzok4l3fjyeehabn5983', '.eJxVjMEOgyAQRP9lzw0BARc99t5vMAus1baBRPBk_Pdq4sXbZN6b2SDQUqHf9gcMtNZpWAsvwxyhBwW3zlP4cjpB_FB6ZxFyqsvsxamIixbxypF_z8u9HUxUpmNNTkpv2k41XlmnpbIjB7Kaj-x51OgYWSE6HdgQWimjbkxHDnlsDSLsfw3gOmY:1txeMW:329iQzfgckNZbr5xSsSaym9u_IIA4HpnE6vS5h7XKMM', '2025-04-10 03:57:00.546915'),
('gty468984vpsytpx1p8bohkfsvrd5hsl', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1uwsHg:BVvxTZ3eqKxFdmG7TTft5-LCuskj9aLg26HddvlebBQ', '2025-09-26 01:09:04.261199'),
('hl91vcctmpd9ksjid3jho69cxuxo6d7q', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1uzM1z:-U1O_n0ouwNA9xMXnwWRmp8LrQFi6Lpb9jCHQwmZnjk', '2025-10-02 21:19:07.506951'),
('i39smjl3qt3er8npcbqmhvmb3fofq7m4', 'eyJjYXJ0Ijp7fX0:1uwsH4:GqMK0-Je-JA4imaF6q0Jz45pkyV3SDeXvZxyW4f4cqY', '2025-09-26 01:08:26.195976'),
('jen597cx768m5xinb80orduh0d8be4fp', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1uzO9k:fSDP8sy_dRmajVX5c5gBB0JuIb2O0Glzzpm4nJJsuKM', '2025-10-02 23:35:16.613066'),
('k61z9ih2yz3zia3kihpz2fy5nvj6q311', 'eyJjYXJ0Ijp7fX0:1u5ao8:2Gy-FxinrQs3tSweDySI8lkj7NP0G_eipsfpFYRw_-c', '2025-05-02 01:46:20.252931'),
('llv5dj0zhcuqgd0ek7pi9f2logghj1r2', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1uwrsg:XhWjgNWqVmhK_bckGWrsFwx57FTHnU-e-iLTayE7GjI', '2025-09-26 00:43:14.047141'),
('me8j1xejq2irtj7l2x2uksjgjmr8zdvi', '.eJxVjEEOgyAURO_CuiEg4Mcuu_cM5AOfYttAIrpqenc1cWF3k3lv5sscrkt2a6PZTZHdmWS3a-cxvKkcIL6wPCsPtSzz5Pmh8JM2PtZIn8fp_h1kbHlfoxXC636QnZfGKiFNooBG0Z49JQWWgCSAVYE0ghEiqk4PaIFSrwHYbwPGjTca:1tYctE:9UQ3VzVValc_NItAJjHBcQJssJZHgg1n2jew-xt7uig', '2025-01-31 03:19:20.489808'),
('msn4qxhrgqbkf2jghgs0nf6gobammf9p', '.eJxVjDsOgzAQBe-ydWTZGNY2ZXrOgNbedUwSgcSnQtw9QaKhfTPzdkg0r9DuxwN62tbSb4vM_cDQgoHbFil9ZDwBv2l8TSpN4zoPUZ2Kuuiiuonl-7zc20Ghpfzr4Dh7bDRzI96H7FBsxmQCGltZY2zm6CJp0k2oBBk12miCcC11Iu3g-AEhOTr7:1vVdgz:8UK7aFddJ4t2f1zvk9vu01rVefa9rhmzjuEFOIP_Xmo', '2025-12-30 22:38:53.079035'),
('oy0e836xsn1wcjmb95jfh5vxynadlfly', '.eJxVjEEOgyAURO_CuiEg4Mcuu_cM5AOfYttAIrpqenc1cWF3k3lv5sscrkt2a6PZTZHdmWS3a-cxvKkcIL6wPCsPtSzz5Pmh8JM2PtZIn8fp_h1kbHlfoxXC636QnZfGKiFNooBG0Z49JQWWgCSAVYE0ghEiqk4PaIFSrwHYbwPGjTca:1tWsEg:05Jv3lBPw6rCSespnX11salmoDvDL8EXHlsqWhtdEkM', '2025-01-26 07:18:14.273416'),
('phiwrmp2w32qqpukgoi5t5wnn1spamsy', 'eyJjYXJ0Ijp7fX0:1u5arj:DlmKXJc7lutSRYnqy1TxSwJAIVKw4a1135bA0Sta0SA', '2025-05-02 01:50:03.808532'),
('qg7v8yammsqkgcenzzizzxzkr2r62saw', '.eJxVjDEOgzAQBP9ydWTZB44NZXregHx3dkwSgYShQvw9INHQ7szsBhzmBdptf0Af1iX3a4lzPwi0YOC2UeBvHE8gnzC-J8XTuMwDqVNRFy2qmyT-Xpd7O8ih5KMmVyEa20S2Gp1UROYZkZyTOnFqasTktFjNRhBZe0rai7FoD-ArZ2D_Axo8Ono:1u5azW:HKq3QvaeKY2PkqOCfIgVgYt-LTNtgJ3lZQkEAmZEGH8', '2025-05-02 01:58:06.802850'),
('r9wvkaxhmv4nxiv3ex5x55vv244we0n1', 'eyJjYXJ0Ijp7fX0:1u5SFI:vctpIftZamNSXj24YYRnbVGqZAmMjVA8vYJ6Cssjp8U', '2025-05-01 16:37:48.663990'),
('tg0idl1suvzu9hvka9masv3u1vnsykc1', '.eJxVjEEOgyAURO_CuiEg4Mcuu_cM5AOfYttAIrpqenc1cWF3k3lv5sscrkt2a6PZTZHdmWS3a-cxvKkcIL6wPCsPtSzz5Pmh8JM2PtZIn8fp_h1kbHlfoxXC636QnZfGKiFNooBG0Z49JQWWgCSAVYE0ghEiqk4PaIFSrwHYbwPGjTca:1tTlDi:uA_FQXF3rkG184DM0YJJMlHq8r-AZ53ET8riE7PCKYs', '2025-01-17 17:12:22.965697'),
('ym6y4e9w5idhznk7tk18qq98osty43o7', 'eyJjYXJ0Ijp7fX0:1u5Vn0:lNt-on6tx0MZ38AuvP9d6FTiC56rYxDMK-wUnyeaBPo', '2025-05-01 20:24:50.241294'),
('zhkqkvhhn6cf94au1c99vbjor593sjrb', '.eJxVjEEOgyAURO_CuiEg4Mcuu_cM5AOfYttAIrpqenc1cWF3k3lv5sscrkt2a6PZTZHdmWS3a-cxvKkcIL6wPCsPtSzz5Pmh8JM2PtZIn8fp_h1kbHlfoxXC636QnZfGKiFNooBG0Z49JQWWgCSAVYE0ghEiqk4PaIFSrwHYbwPGjTca:1tQDCx:AtCa8CZKT1LYWb14WXZXgzyVCty9f8CDusFM3TmA_xI', '2025-01-07 22:16:55.629113');

-- --------------------------------------------------------

--
-- Table structure for table `ecom_category`
--

CREATE TABLE `ecom_category` (
  `id` bigint(20) NOT NULL,
  `name` varchar(255) NOT NULL,
  `slug` varchar(255) NOT NULL,
  `date_added` datetime(6) NOT NULL,
  `date_updated` datetime(6) NOT NULL,
  `is_featured` tinyint(1) NOT NULL,
  `status` tinyint(1) NOT NULL,
  `parent_id` bigint(20) DEFAULT NULL,
  `category_image` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ecom_category`
--

INSERT INTO `ecom_category` (`id`, `name`, `slug`, `date_added`, `date_updated`, `is_featured`, `status`, `parent_id`, `category_image`) VALUES
(2, 'Test Cat', 'test-cat', '2025-01-17 06:41:53.655461', '2025-01-17 06:41:53.655519', 0, 1, NULL, 'category_images/mario-poster.png'),
(3, 'Test Cat 2', 'test-cat-2', '2025-01-17 06:45:25.039418', '2025-01-17 06:45:25.039476', 0, 1, 2, 'category_images/fav-icon.ico');

-- --------------------------------------------------------

--
-- Table structure for table `ecom_product`
--

CREATE TABLE `ecom_product` (
  `id` bigint(20) NOT NULL,
  `name` varchar(255) NOT NULL,
  `sku` varchar(255) DEFAULT NULL,
  `slug` varchar(255) NOT NULL,
  `price` decimal(10,2) DEFAULT NULL,
  `in_stock` tinyint(1) NOT NULL,
  `is_featured` tinyint(1) NOT NULL,
  `date_added` datetime(6) NOT NULL,
  `date_updated` datetime(6) NOT NULL,
  `status` tinyint(1) NOT NULL,
  `category_id` bigint(20) DEFAULT NULL,
  `product_image` varchar(100) DEFAULT NULL,
  `long_description` longtext DEFAULT NULL,
  `short_description` longtext DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ecom_product`
--

INSERT INTO `ecom_product` (`id`, `name`, `sku`, `slug`, `price`, `in_stock`, `is_featured`, `date_added`, `date_updated`, `status`, `category_id`, `product_image`, `long_description`, `short_description`) VALUES
(1, 'Test Pr', '7894564', 'test-pr', 12.00, 1, 0, '2025-01-17 06:42:33.501328', '2025-11-24 16:01:17.189118', 1, 2, 'product_images/book-boy.png', '<p>test longdesc</p>', '<p>test short desc</p>'),
(2, 'Test Pr 2', NULL, 'test-pr-2', 5.00, 1, 0, '2025-01-17 06:45:52.708568', '2025-01-17 06:48:43.342416', 1, 3, 'product_images/pngimg.com_-_mario_PNG53.png', '<p>qwezxc</p>', '<p>aasddqwe</p>');

-- --------------------------------------------------------

--
-- Table structure for table `inquiry_inquiry`
--

CREATE TABLE `inquiry_inquiry` (
  `id` bigint(20) NOT NULL,
  `name` varchar(100) NOT NULL,
  `email` varchar(254) NOT NULL,
  `phone` varchar(18) NOT NULL,
  `message` longtext NOT NULL,
  `status` int(11) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `venue` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `inquiry_inquiry`
--

INSERT INTO `inquiry_inquiry` (`id`, `name`, `email`, `phone`, `message`, `status`, `created_at`, `venue`) VALUES
(1, 'John Doe', 'johndoe@example.com', '1234567890', 'Hello, I have an inquiry.', 0, '2025-03-27 03:32:00.000000', 'Conference Hall');

-- --------------------------------------------------------

--
-- Table structure for table `order_order`
--

CREATE TABLE `order_order` (
  `id` bigint(20) NOT NULL,
  `order_number` varchar(255) NOT NULL,
  `order_name` varchar(255) DEFAULT NULL,
  `order_phone` varchar(50) DEFAULT NULL,
  `order_email` varchar(254) DEFAULT NULL,
  `order_billing_address` varchar(255) NOT NULL,
  `order_billing_city` varchar(50) NOT NULL,
  `order_billing_state` varchar(50) NOT NULL,
  `order_billing_phone` varchar(50) NOT NULL,
  `order_billing_email` varchar(50) NOT NULL,
  `order_shipping_address` varchar(255) NOT NULL,
  `order_shipping_city` varchar(50) NOT NULL,
  `order_shipping_state` varchar(50) NOT NULL,
  `order_shipping_email` varchar(254) DEFAULT NULL,
  `due_date` date DEFAULT NULL,
  `order_subtotal` decimal(12,2) DEFAULT NULL,
  `order_tax` decimal(12,2) DEFAULT NULL,
  `order_total` decimal(12,2) DEFAULT NULL,
  `order_status` int(11) NOT NULL,
  `order_payment_status` varchar(50) NOT NULL,
  `order_date` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `client_id` bigint(20) DEFAULT NULL,
  `order_notes` longtext DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `order_order`
--

INSERT INTO `order_order` (`id`, `order_number`, `order_name`, `order_phone`, `order_email`, `order_billing_address`, `order_billing_city`, `order_billing_state`, `order_billing_phone`, `order_billing_email`, `order_shipping_address`, `order_shipping_city`, `order_shipping_state`, `order_shipping_email`, `due_date`, `order_subtotal`, `order_tax`, `order_total`, `order_status`, `order_payment_status`, `order_date`, `updated_at`, `client_id`, `order_notes`) VALUES
(11, '2025111001', 'Jake Hailey', '123123123123', 'admin@admin.com', '1234 Elm Street, Apt 56B', 'Springfield,', 'IL 62704', '1234567891', 'adsf@gmail.com', '789 Oak Avenue', 'Los Angeles,', 'CA 90001', 'adsf@gmail.com', '2025-12-31', 5000.00, 150.00, 5150.00, 1, '1', '2025-11-24 16:41:01.412807', '2025-11-24 16:51:47.739120', 1, 'Lorem ipsum dolor sit amet consectetur adipisicing elit. Perspiciatis cupiditate labore quae veritatis vel quidem doloremque error laudantium adipisci blanditiis?'),
(12, '2025111002', 'Jake Hailey', '123123123123', 'admin@admin.com', '1234 Elm Street, Apt 56B', 'Springfield,', 'IL 62704', '+1-0101-1123', 'michael@gmail.com', '789 Oak Avenue', 'Los Angeles,', 'CA 90001', 'jack@gmail.com', '2025-12-31', 96.00, 150.06, 246.06, 1, '1', '2025-11-24 16:44:28.255301', '2025-12-16 22:35:21.020154', NULL, 'Lorem ipsum dolor sit amet consectetur adipisicing elit. Perspiciatis cupiditate labore quae veritatis vel quidem doloremque error laudantium adipisci blanditiis? Lorem ipsum dolor sit amet consectetur adipisicing elit. Perspiciatis cupiditate labore quae veritatis vel quidem doloremque error laudantium adipisci blanditiis?');

-- --------------------------------------------------------

--
-- Table structure for table `order_orderitem`
--

CREATE TABLE `order_orderitem` (
  `id` bigint(20) NOT NULL,
  `item_name` varchar(255) NOT NULL,
  `quantity` int(10) UNSIGNED NOT NULL CHECK (`quantity` >= 0),
  `order_id` bigint(20) NOT NULL,
  `product_id` bigint(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `order_orderitem`
--

INSERT INTO `order_orderitem` (`id`, `item_name`, `quantity`, `order_id`, `product_id`) VALUES
(7, 'SEO / SMM 2 Websites (2 Years)', 1, 11, 1),
(8, 'Brand Testing', 7, 12, 1),
(10, 'Security / SMM 2 Websites (2 Years)', 1, 12, 1);

-- --------------------------------------------------------

--
-- Table structure for table `site_configuration_siteconfiguration`
--

CREATE TABLE `site_configuration_siteconfiguration` (
  `id` bigint(20) NOT NULL,
  `logo` varchar(100) DEFAULT NULL,
  `favicon` varchar(100) DEFAULT NULL,
  `site_name` varchar(255) DEFAULT NULL,
  `site_copyright` varchar(255) DEFAULT NULL,
  `site_contact` int(11) DEFAULT NULL,
  `site_email` varchar(254) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `site_configuration_siteconfiguration`
--

INSERT INTO `site_configuration_siteconfiguration` (`id`, `logo`, `favicon`, `site_name`, `site_copyright`, `site_contact`, `site_email`) VALUES
(1, 'logos/logo.png', 'favicons/logo.png', 'StarterKit', 'StarterKit - Developed by Custom Team. All Rights Reserved.', NULL, 'admin@admin.com');

-- --------------------------------------------------------

--
-- Table structure for table `userauth_passwordresettoken`
--

CREATE TABLE `userauth_passwordresettoken` (
  `id` bigint(20) NOT NULL,
  `token` varchar(100) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `is_used` tinyint(1) NOT NULL,
  `user_id` bigint(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `userauth_profile`
--

CREATE TABLE `userauth_profile` (
  `id` bigint(20) NOT NULL,
  `bio` longtext DEFAULT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `address` longtext DEFAULT NULL,
  `city` longtext DEFAULT NULL,
  `zipcode` longtext DEFAULT NULL,
  `social_media_link` longtext DEFAULT NULL,
  `profile_picture` varchar(100) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL,
  `country` longtext DEFAULT NULL,
  `state` longtext DEFAULT NULL,
  `is_online` tinyint(1) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `userauth_profile`
--

INSERT INTO `userauth_profile` (`id`, `bio`, `phone`, `address`, `city`, `zipcode`, `social_media_link`, `profile_picture`, `user_id`, `country`, `state`, `is_online`) VALUES
(1, 'undefined', '123123123123', 'ashgd jhsgda j', 'undefined', '78945', 'undefined', 'profile_pics/pngimg_zgWGQgN.com_-_mario_PNG53.png', 1, 'United Kingdom', 'Californiaa', 1);

-- --------------------------------------------------------

--
-- Table structure for table `userauth_user`
--

CREATE TABLE `userauth_user` (
  `id` bigint(20) NOT NULL,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(4) NOT NULL,
  `first_name` varchar(30) DEFAULT NULL,
  `last_name` varchar(30) DEFAULT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `email` varchar(254) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `userauth_user`
--

INSERT INTO `userauth_user` (`id`, `password`, `last_login`, `is_superuser`, `first_name`, `last_name`, `is_staff`, `is_active`, `date_joined`, `email`) VALUES
(1, 'pbkdf2_sha256$1000000$X6Hbxbs2p6dPOcPfaGkICP$lHZ+9FbBGWbO5wYMrJ5+fEzdPZAiaDfSdftCjvFoA4E=', '2025-12-16 19:23:15.741245', 1, 'Jake', 'Hailey', 1, 1, '2024-12-24 22:02:45.000000', 'admin@admin.com');

-- --------------------------------------------------------

--
-- Table structure for table `userauth_user_groups`
--

CREATE TABLE `userauth_user_groups` (
  `id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `userauth_user_user_permissions`
--

CREATE TABLE `userauth_user_user_permissions` (
  `id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `auth_group`
--
ALTER TABLE `auth_group`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

--
-- Indexes for table `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  ADD KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`);

--
-- Indexes for table `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`);

--
-- Indexes for table `chat_private_chat`
--
ALTER TABLE `chat_private_chat`
  ADD PRIMARY KEY (`id`),
  ADD KEY `chat_private_chat_receiver_id_0a95e626_fk_userauth_user_id` (`receiver_id`),
  ADD KEY `chat_private_chat_sender_id_5a22996c_fk_userauth_user_id` (`sender_id`);

--
-- Indexes for table `cms_cmscomponent`
--
ALTER TABLE `cms_cmscomponent`
  ADD PRIMARY KEY (`id`),
  ADD KEY `cms_cmscomponent_page_id_4ed40a12_fk_cms_page_id` (`page_id`);

--
-- Indexes for table `cms_page`
--
ALTER TABLE `cms_page`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `slug` (`slug`);

--
-- Indexes for table `debug_toolbar_historyentry`
--
ALTER TABLE `debug_toolbar_historyentry`
  ADD PRIMARY KEY (`request_id`);

--
-- Indexes for table `django_admin_log`
--
ALTER TABLE `django_admin_log`
  ADD PRIMARY KEY (`id`),
  ADD KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  ADD KEY `django_admin_log_user_id_c564eba6_fk_userauth_user_id` (`user_id`);

--
-- Indexes for table `django_content_type`
--
ALTER TABLE `django_content_type`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`);

--
-- Indexes for table `django_migrations`
--
ALTER TABLE `django_migrations`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `django_session`
--
ALTER TABLE `django_session`
  ADD PRIMARY KEY (`session_key`),
  ADD KEY `django_session_expire_date_a5c62663` (`expire_date`);

--
-- Indexes for table `ecom_category`
--
ALTER TABLE `ecom_category`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `slug` (`slug`),
  ADD KEY `ecom_category_parent_id_cbe5f4ca_fk_ecom_category_id` (`parent_id`);

--
-- Indexes for table `ecom_product`
--
ALTER TABLE `ecom_product`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `slug` (`slug`),
  ADD KEY `ecom_product_category_id_fce99d01_fk_ecom_category_id` (`category_id`);

--
-- Indexes for table `inquiry_inquiry`
--
ALTER TABLE `inquiry_inquiry`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `order_order`
--
ALTER TABLE `order_order`
  ADD PRIMARY KEY (`id`),
  ADD KEY `order_order_client_id_8dc70a8e_fk_userauth_user_id` (`client_id`);

--
-- Indexes for table `order_orderitem`
--
ALTER TABLE `order_orderitem`
  ADD PRIMARY KEY (`id`),
  ADD KEY `order_orderitem_order_id_aba34f44_fk_order_order_id` (`order_id`),
  ADD KEY `order_orderitem_product_id_c5c6b07a_fk_ecom_product_id` (`product_id`);

--
-- Indexes for table `site_configuration_siteconfiguration`
--
ALTER TABLE `site_configuration_siteconfiguration`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `userauth_passwordresettoken`
--
ALTER TABLE `userauth_passwordresettoken`
  ADD PRIMARY KEY (`id`),
  ADD KEY `userauth_passwordresettoken_user_id_e9dbbb51_fk_userauth_user_id` (`user_id`);

--
-- Indexes for table `userauth_profile`
--
ALTER TABLE `userauth_profile`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `user_id` (`user_id`);

--
-- Indexes for table `userauth_user`
--
ALTER TABLE `userauth_user`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indexes for table `userauth_user_groups`
--
ALTER TABLE `userauth_user_groups`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `userauth_user_groups_user_id_group_id_46e5f227_uniq` (`user_id`,`group_id`),
  ADD KEY `userauth_user_groups_group_id_248add28_fk_auth_group_id` (`group_id`);

--
-- Indexes for table `userauth_user_user_permissions`
--
ALTER TABLE `userauth_user_user_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `userauth_user_user_permi_user_id_permission_id_ce5f9d7d_uniq` (`user_id`,`permission_id`),
  ADD KEY `userauth_user_user_p_permission_id_f1415beb_fk_auth_perm` (`permission_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `auth_group`
--
ALTER TABLE `auth_group`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `auth_permission`
--
ALTER TABLE `auth_permission`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=81;

--
-- AUTO_INCREMENT for table `chat_private_chat`
--
ALTER TABLE `chat_private_chat`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cms_cmscomponent`
--
ALTER TABLE `cms_cmscomponent`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `cms_page`
--
ALTER TABLE `cms_page`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `django_admin_log`
--
ALTER TABLE `django_admin_log`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=116;

--
-- AUTO_INCREMENT for table `django_content_type`
--
ALTER TABLE `django_content_type`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=21;

--
-- AUTO_INCREMENT for table `django_migrations`
--
ALTER TABLE `django_migrations`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=61;

--
-- AUTO_INCREMENT for table `ecom_category`
--
ALTER TABLE `ecom_category`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `ecom_product`
--
ALTER TABLE `ecom_product`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `inquiry_inquiry`
--
ALTER TABLE `inquiry_inquiry`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `order_order`
--
ALTER TABLE `order_order`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT for table `order_orderitem`
--
ALTER TABLE `order_orderitem`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT for table `site_configuration_siteconfiguration`
--
ALTER TABLE `site_configuration_siteconfiguration`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `userauth_passwordresettoken`
--
ALTER TABLE `userauth_passwordresettoken`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `userauth_profile`
--
ALTER TABLE `userauth_profile`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `userauth_user`
--
ALTER TABLE `userauth_user`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=18;

--
-- AUTO_INCREMENT for table `userauth_user_groups`
--
ALTER TABLE `userauth_user_groups`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `userauth_user_user_permissions`
--
ALTER TABLE `userauth_user_user_permissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`);

--
-- Constraints for table `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`);

--
-- Constraints for table `chat_private_chat`
--
ALTER TABLE `chat_private_chat`
  ADD CONSTRAINT `chat_private_chat_receiver_id_0a95e626_fk_userauth_user_id` FOREIGN KEY (`receiver_id`) REFERENCES `userauth_user` (`id`),
  ADD CONSTRAINT `chat_private_chat_sender_id_5a22996c_fk_userauth_user_id` FOREIGN KEY (`sender_id`) REFERENCES `userauth_user` (`id`);

--
-- Constraints for table `cms_cmscomponent`
--
ALTER TABLE `cms_cmscomponent`
  ADD CONSTRAINT `cms_cmscomponent_page_id_4ed40a12_fk_cms_page_id` FOREIGN KEY (`page_id`) REFERENCES `cms_page` (`id`);

--
-- Constraints for table `django_admin_log`
--
ALTER TABLE `django_admin_log`
  ADD CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  ADD CONSTRAINT `django_admin_log_user_id_c564eba6_fk_userauth_user_id` FOREIGN KEY (`user_id`) REFERENCES `userauth_user` (`id`);

--
-- Constraints for table `ecom_category`
--
ALTER TABLE `ecom_category`
  ADD CONSTRAINT `ecom_category_parent_id_cbe5f4ca_fk_ecom_category_id` FOREIGN KEY (`parent_id`) REFERENCES `ecom_category` (`id`);

--
-- Constraints for table `ecom_product`
--
ALTER TABLE `ecom_product`
  ADD CONSTRAINT `ecom_product_category_id_fce99d01_fk_ecom_category_id` FOREIGN KEY (`category_id`) REFERENCES `ecom_category` (`id`);

--
-- Constraints for table `order_order`
--
ALTER TABLE `order_order`
  ADD CONSTRAINT `order_order_client_id_8dc70a8e_fk_userauth_user_id` FOREIGN KEY (`client_id`) REFERENCES `userauth_user` (`id`);

--
-- Constraints for table `order_orderitem`
--
ALTER TABLE `order_orderitem`
  ADD CONSTRAINT `order_orderitem_order_id_aba34f44_fk_order_order_id` FOREIGN KEY (`order_id`) REFERENCES `order_order` (`id`),
  ADD CONSTRAINT `order_orderitem_product_id_c5c6b07a_fk_ecom_product_id` FOREIGN KEY (`product_id`) REFERENCES `ecom_product` (`id`);

--
-- Constraints for table `userauth_passwordresettoken`
--
ALTER TABLE `userauth_passwordresettoken`
  ADD CONSTRAINT `userauth_passwordresettoken_user_id_e9dbbb51_fk_userauth_user_id` FOREIGN KEY (`user_id`) REFERENCES `userauth_user` (`id`);

--
-- Constraints for table `userauth_profile`
--
ALTER TABLE `userauth_profile`
  ADD CONSTRAINT `userauth_profile_user_id_7b8dd0b9_fk_userauth_user_id` FOREIGN KEY (`user_id`) REFERENCES `userauth_user` (`id`);

--
-- Constraints for table `userauth_user_groups`
--
ALTER TABLE `userauth_user_groups`
  ADD CONSTRAINT `userauth_user_groups_group_id_248add28_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  ADD CONSTRAINT `userauth_user_groups_user_id_4e653733_fk_userauth_user_id` FOREIGN KEY (`user_id`) REFERENCES `userauth_user` (`id`);

--
-- Constraints for table `userauth_user_user_permissions`
--
ALTER TABLE `userauth_user_user_permissions`
  ADD CONSTRAINT `userauth_user_user_p_permission_id_f1415beb_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `userauth_user_user_p_user_id_e644b2fd_fk_userauth_` FOREIGN KEY (`user_id`) REFERENCES `userauth_user` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
