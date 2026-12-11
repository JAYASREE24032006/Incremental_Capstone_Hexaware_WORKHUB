CREATE DATABASE IF NOT EXISTS WorkHubDB;
USE WorkHubDB;

CREATE TABLE IF NOT EXISTS Plant (
    PlantID    INT AUTO_INCREMENT PRIMARY KEY,
    PlantName  VARCHAR(100) NOT NULL,
    City       VARCHAR(50)  NOT NULL
);

CREATE TABLE IF NOT EXISTS Department (
    DepartmentID   INT AUTO_INCREMENT PRIMARY KEY,
    DepartmentName VARCHAR(100) NOT NULL,
    PlantID        INT NOT NULL,
    FOREIGN KEY (PlantID) REFERENCES Plant(PlantID)
);

CREATE TABLE IF NOT EXISTS Employee (
    EmployeeID   INT AUTO_INCREMENT PRIMARY KEY,
    FirstName    VARCHAR(50)  NOT NULL,
    LastName     VARCHAR(50)  NOT NULL,
    Email        VARCHAR(100) NOT NULL UNIQUE,
    DepartmentID INT NOT NULL,
    ManagerID    INT NULL,
    HireDate     DATE NOT NULL,
    Salary       DECIMAL(12,2) NOT NULL,
    CHECK (Salary >= 0),
    FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID),
    FOREIGN KEY (ManagerID) REFERENCES Employee(EmployeeID)
);

CREATE TABLE IF NOT EXISTS LeaveRequest (
    LeaveID    INT AUTO_INCREMENT PRIMARY KEY,
    EmployeeID INT NOT NULL,
    LeaveType  VARCHAR(30) NOT NULL,
    StartDate  DATE NOT NULL,
    EndDate    DATE NOT NULL,
    Status     VARCHAR(20) NOT NULL DEFAULT 'Pending',
     CHECK (EndDate >= StartDate),
    CHECK (Status IN ('Pending','Approved','Rejected','Cancelled')),
    FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID)
);

CREATE TABLE IF NOT EXISTS Timesheet (
    TimesheetID   INT AUTO_INCREMENT PRIMARY KEY,
    EmployeeID    INT NOT NULL,
    WorkDate      DATE NOT NULL,
    HoursWorked   DECIMAL(4,2) NOT NULL,
    OvertimeHours DECIMAL(4,2) NOT NULL DEFAULT 0,
       CHECK (HoursWorked >= 0 AND HoursWorked <= 24),
    CHECK (OvertimeHours >= 0),
    FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID)
);

CREATE TABLE IF NOT EXISTS PerformanceReview (
    ReviewID   INT AUTO_INCREMENT PRIMARY KEY,
    EmployeeID INT NOT NULL,
    ReviewerID INT NOT NULL,
    ReviewDate DATE NOT NULL,
    Rating     INT NOT NULL,
    Comments   VARCHAR(500),
    CHECK (Rating BETWEEN 1 AND 5),
    FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID),
    FOREIGN KEY (ReviewerID) REFERENCES Employee(EmployeeID)
);

INSERT IGNORE INTO Plant (PlantID, PlantName, City) VALUES
(1, 'Ferrovia Chennai Works', 'Chennai'),
(2, 'Ferrovia Pune Works', 'Pune'),
(3, 'Ferrovia Coimbatore Works', 'Coimbatore'),
(4, 'Ferrovia Hosur Works', 'Hosur'),
(5, 'Training Plant 5', 'Salem'),
(6, 'Training Plant 6', 'Madurai'),
(7, 'Training Plant 7', 'Trichy'),
(8, 'Training Plant 8', 'Erode'),
(9, 'Training Plant 9', 'Tiruppur'),
(10, 'Training Plant 10', 'Vellore');

INSERT IGNORE INTO Department (DepartmentID, DepartmentName, PlantID) VALUES
(1, 'Production', 1),
(2, 'Quality Assurance', 1),
(3, 'Human Resources', 1),
(4, 'Production', 2),
(5, 'Maintenance', 2),
(6, 'Production', 3),
(7, 'Logistics', 3),
(8, 'Production', 4),
(9, 'Training', 5),
(10, 'Administration', 6);

INSERT IGNORE INTO Employee (EmployeeID, FirstName, LastName, Email, DepartmentID, ManagerID, HireDate, Salary) VALUES
(1, 'Ananya', 'Krishnan', 'ananya.krishnan@ferrovia.example', 3, NULL, '2012-04-02', 3200000.00),
(2, 'Rajesh', 'Iyer', 'rajesh.iyer@ferrovia.example', 1, 1, '2014-06-16', 2100000.00),
(3, 'Meera', 'Nair', 'meera.nair@ferrovia.example', 2, 1, '2015-01-12', 1950000.00),
(4, 'Suresh', 'Patil', 'suresh.patil@ferrovia.example', 4, 1, '2013-09-01', 2100000.00),
(5, 'Kavita', 'Deshmukh', 'kavita.deshmukh@ferrovia.example', 5, 4, '2016-03-21', 1800000.00),
(6, 'Arun', 'Venkatesh', 'arun.venkatesh@ferrovia.example', 6, 1, '2014-11-10', 2050000.00),
(7, 'Divya', 'Raman', 'divya.raman@ferrovia.example', 7, 6, '2017-02-06', 1700000.00),
(8, 'Imran', 'Sheikh', 'imran.sheikh@ferrovia.example', 8, 1, '2015-08-17', 2000000.00),
(9, 'Pooja', 'Menon', 'pooja.menon@ferrovia.example', 3, 1, '2018-05-14', 1200000.00),
(10, 'Karthik', 'Subramanian', 'karthik.subramanian@ferrovia.example', 1, 2, '2019-07-01', 620000.00),
(11, 'Lakshmi', 'Narayanan', 'lakshmi.narayanan@ferrovia.example', 1, 2, '2020-02-03', 580000.00),
(12, 'Vignesh', 'Kumar', 'vignesh.kumar@ferrovia.example', 1, 2, '2021-09-13', 540000.00),
(13, 'Priya', 'Sharma', 'priya.sharma@ferrovia.example', 2, 3, '2019-10-07', 700000.00),
(14, 'Rohit', 'Verma', 'rohit.verma@ferrovia.example', 2, 3, '2022-01-17', 650000.00),
(15, 'Sanjay', 'Joshi', 'sanjay.joshi@ferrovia.example', 4, 4, '2018-12-03', 610000.00),
(16, 'Anita', 'Kulkarni', 'anita.kulkarni@ferrovia.example', 4, 4, '2020-06-22', 575000.00),
(17, 'Vikram', 'Bhosale', 'vikram.bhosale@ferrovia.example', 4, 4, '2021-03-15', 560000.00),
(18, 'Deepa', 'Chandran', 'deepa.chandran@ferrovia.example', 5, 5, '2019-04-29', 640000.00),
(19, 'Mohan', 'Pillai', 'mohan.pillai@ferrovia.example', 5, 5, '2022-08-08', 590000.00),
(20, 'Gautham', 'Rao', 'gautham.rao@ferrovia.example', 6, 6, '2018-09-10', 600000.00);

INSERT IGNORE INTO LeaveRequest (LeaveID, EmployeeID, LeaveType, StartDate, EndDate, Status) VALUES
(1, 10, 'Annual', '2026-12-21', '2026-12-24', 'Pending'),
(2, 11, 'Sick', '2026-11-18', '2026-11-19', 'Approved'),
(3, 12, 'Annual', '2026-12-07', '2026-12-18', 'Approved'),
(4, 13, 'Casual', '2026-12-15', '2026-12-15', 'Pending'),
(5, 15, 'Annual', '2026-08-03', '2026-08-14', 'Approved'),
(6, 16, 'Sick', '2026-10-05', '2026-10-07', 'Approved'),
(7, 18, 'Annual', '2026-12-28', '2027-01-02', 'Pending'),
(8, 20, 'Casual', '2026-09-21', '2026-09-22', 'Rejected'),
(9, 19, 'Annual', '2026-12-23', '2026-12-24', 'Pending'),
(10, 14, 'Sick', '2026-11-26', '2026-11-26', 'Approved');

INSERT IGNORE INTO Timesheet (TimesheetID, EmployeeID, WorkDate, HoursWorked, OvertimeHours) VALUES
(1, 1, '2026-11-02', 8, 0),
(2, 1, '2026-11-03', 8, 0),
(3, 1, '2026-11-04', 8, 0),
(4, 1, '2026-11-05', 8, 0),
(5, 1, '2026-11-06', 8, 0),
(6, 1, '2026-11-09', 8, 0),
(7, 1, '2026-11-10', 8, 0),
(8, 1, '2026-11-11', 8, 0),
(9, 1, '2026-11-12', 8, 0),
(10, 1, '2026-11-13', 8, 0),
(11, 2, '2026-11-02', 8, 0),
(12, 2, '2026-11-03', 8, 0),
(13, 2, '2026-11-04', 8, 0),
(14, 2, '2026-11-05', 8, 0),
(15, 2, '2026-11-06', 8, 0),
(16, 2, '2026-11-09', 8, 0),
(17, 2, '2026-11-10', 8, 0),
(18, 2, '2026-11-11', 8, 0),
(19, 2, '2026-11-12', 8, 0),
(20, 2, '2026-11-13', 8, 0),
(21, 3, '2026-11-02', 8, 1),
(22, 3, '2026-11-03', 8, 1),
(23, 3, '2026-11-04', 8, 1),
(24, 3, '2026-11-05', 8, 1),
(25, 3, '2026-11-06', 8, 1),
(26, 3, '2026-11-09', 8, 1),
(27, 3, '2026-11-10', 8, 1),
(28, 3, '2026-11-11', 8, 1),
(29, 3, '2026-11-12', 8, 1),
(30, 3, '2026-11-13', 8, 1),
(31, 4, '2026-11-02', 8, 0),
(32, 4, '2026-11-03', 8, 0),
(33, 4, '2026-11-04', 8, 0),
(34, 4, '2026-11-05', 8, 0),
(35, 4, '2026-11-06', 8, 0),
(36, 4, '2026-11-09', 8, 0),
(37, 4, '2026-11-10', 8, 0),
(38, 4, '2026-11-11', 8, 0),
(39, 4, '2026-11-12', 8, 0),
(40, 4, '2026-11-13', 8, 0),
(41, 5, '2026-11-02', 8, 0),
(42, 5, '2026-11-03', 8, 0),
(43, 5, '2026-11-04', 8, 0),
(44, 5, '2026-11-05', 8, 0),
(45, 5, '2026-11-06', 8, 0),
(46, 5, '2026-11-09', 8, 0),
(47, 5, '2026-11-10', 8, 0),
(48, 5, '2026-11-11', 8, 0),
(49, 5, '2026-11-12', 8, 0),
(50, 5, '2026-11-13', 8, 0),
(51, 6, '2026-11-02', 8, 1),
(52, 6, '2026-11-03', 8, 1),
(53, 6, '2026-11-04', 8, 1),
(54, 6, '2026-11-05', 8, 1),
(55, 6, '2026-11-06', 8, 1),
(56, 6, '2026-11-09', 8, 1),
(57, 6, '2026-11-10', 8, 1),
(58, 6, '2026-11-11', 8, 1),
(59, 6, '2026-11-12', 8, 1),
(60, 6, '2026-11-13', 8, 1),
(61, 7, '2026-11-02', 8, 0),
(62, 7, '2026-11-03', 8, 0),
(63, 7, '2026-11-04', 8, 0),
(64, 7, '2026-11-05', 8, 0),
(65, 7, '2026-11-06', 8, 0),
(66, 7, '2026-11-09', 8, 0),
(67, 7, '2026-11-10', 8, 0),
(68, 7, '2026-11-11', 8, 0),
(69, 7, '2026-11-12', 8, 0),
(70, 7, '2026-11-13', 8, 0),
(71, 8, '2026-11-02', 8, 0),
(72, 8, '2026-11-03', 8, 0),
(73, 8, '2026-11-04', 8, 0),
(74, 8, '2026-11-05', 8, 0),
(75, 8, '2026-11-06', 8, 0),
(76, 8, '2026-11-09', 8, 0),
(77, 8, '2026-11-10', 8, 0),
(78, 8, '2026-11-11', 8, 0),
(79, 8, '2026-11-12', 8, 0),
(80, 8, '2026-11-13', 8, 0),
(81, 9, '2026-11-02', 8, 1),
(82, 9, '2026-11-03', 8, 1),
(83, 9, '2026-11-04', 8, 1),
(84, 9, '2026-11-05', 8, 1),
(85, 9, '2026-11-06', 8, 1),
(86, 9, '2026-11-09', 8, 1),
(87, 9, '2026-11-10', 8, 1),
(88, 9, '2026-11-11', 8, 1),
(89, 9, '2026-11-12', 8, 1),
(90, 9, '2026-11-13', 8, 1),
(91, 10, '2026-11-02', 8, 0),
(92, 10, '2026-11-03', 8, 0),
(93, 10, '2026-11-04', 8, 0),
(94, 10, '2026-11-05', 8, 0),
(95, 10, '2026-11-06', 8, 0),
(96, 10, '2026-11-09', 8, 0),
(97, 10, '2026-11-10', 8, 0),
(98, 10, '2026-11-11', 8, 0),
(99, 10, '2026-11-12', 8, 0),
(100, 10, '2026-11-13', 8, 0),
(101, 11, '2026-11-02', 8, 0),
(102, 11, '2026-11-03', 8, 0),
(103, 11, '2026-11-04', 8, 0),
(104, 11, '2026-11-05', 8, 0),
(105, 11, '2026-11-06', 8, 0),
(106, 11, '2026-11-09', 8, 0),
(107, 11, '2026-11-10', 8, 0),
(108, 11, '2026-11-11', 8, 0),
(109, 11, '2026-11-12', 8, 0),
(110, 11, '2026-11-13', 8, 0),
(111, 12, '2026-11-02', 8, 1),
(112, 12, '2026-11-03', 8, 1),
(113, 12, '2026-11-04', 8, 1),
(114, 12, '2026-11-05', 8, 1),
(115, 12, '2026-11-06', 8, 1),
(116, 12, '2026-11-09', 8, 1),
(117, 12, '2026-11-10', 8, 1),
(118, 12, '2026-11-11', 8, 1),
(119, 12, '2026-11-12', 8, 1),
(120, 12, '2026-11-13', 8, 1),
(121, 13, '2026-11-02', 8, 0),
(122, 13, '2026-11-03', 8, 0),
(123, 13, '2026-11-04', 8, 0),
(124, 13, '2026-11-05', 8, 0),
(125, 13, '2026-11-06', 8, 0),
(126, 13, '2026-11-09', 8, 0),
(127, 13, '2026-11-10', 8, 0),
(128, 13, '2026-11-11', 8, 0),
(129, 13, '2026-11-12', 8, 0),
(130, 13, '2026-11-13', 8, 0),
(131, 14, '2026-11-02', 8, 0),
(132, 14, '2026-11-03', 8, 0),
(133, 14, '2026-11-04', 8, 0),
(134, 14, '2026-11-05', 8, 0),
(135, 14, '2026-11-06', 8, 0),
(136, 14, '2026-11-09', 8, 0),
(137, 14, '2026-11-10', 8, 0),
(138, 14, '2026-11-11', 8, 0),
(139, 14, '2026-11-12', 8, 0),
(140, 14, '2026-11-13', 8, 0),
(141, 15, '2026-11-02', 8, 1),
(142, 15, '2026-11-03', 8, 1),
(143, 15, '2026-11-04', 8, 1),
(144, 15, '2026-11-05', 8, 1),
(145, 15, '2026-11-06', 8, 1),
(146, 15, '2026-11-09', 8, 1),
(147, 15, '2026-11-10', 8, 1),
(148, 15, '2026-11-11', 8, 1),
(149, 15, '2026-11-12', 8, 1),
(150, 15, '2026-11-13', 8, 1),
(151, 16, '2026-11-02', 8, 0),
(152, 16, '2026-11-03', 8, 0),
(153, 16, '2026-11-04', 8, 0),
(154, 16, '2026-11-05', 8, 0),
(155, 16, '2026-11-06', 8, 0),
(156, 16, '2026-11-09', 8, 0),
(157, 16, '2026-11-10', 8, 0),
(158, 16, '2026-11-11', 8, 0),
(159, 16, '2026-11-12', 8, 0),
(160, 16, '2026-11-13', 8, 0),
(161, 17, '2026-11-02', 8, 0),
(162, 17, '2026-11-03', 8, 0),
(163, 17, '2026-11-04', 8, 0),
(164, 17, '2026-11-05', 8, 0),
(165, 17, '2026-11-06', 8, 0),
(166, 17, '2026-11-09', 8, 0),
(167, 17, '2026-11-10', 8, 0),
(168, 17, '2026-11-11', 8, 0),
(169, 17, '2026-11-12', 8, 0),
(170, 17, '2026-11-13', 8, 0),
(171, 18, '2026-11-02', 8, 1),
(172, 18, '2026-11-03', 8, 1),
(173, 18, '2026-11-04', 8, 1),
(174, 18, '2026-11-05', 8, 1),
(175, 18, '2026-11-06', 8, 1),
(176, 18, '2026-11-09', 8, 1),
(177, 18, '2026-11-10', 8, 1),
(178, 18, '2026-11-11', 8, 1),
(179, 18, '2026-11-12', 8, 1),
(180, 18, '2026-11-13', 8, 1),
(181, 19, '2026-11-02', 8, 0),
(182, 19, '2026-11-03', 8, 0),
(183, 19, '2026-11-04', 8, 0),
(184, 19, '2026-11-05', 8, 0),
(185, 19, '2026-11-06', 8, 0),
(186, 19, '2026-11-09', 8, 0),
(187, 19, '2026-11-10', 8, 0),
(188, 19, '2026-11-11', 8, 0),
(189, 19, '2026-11-12', 8, 0),
(190, 19, '2026-11-13', 8, 0),
(191, 20, '2026-11-02', 8, 0),
(192, 20, '2026-11-03', 8, 0),
(193, 20, '2026-11-04', 8, 0),
(194, 20, '2026-11-05', 8, 0),
(195, 20, '2026-11-06', 8, 0),
(196, 20, '2026-11-09', 8, 0),
(197, 20, '2026-11-10', 8, 0),
(198, 20, '2026-11-11', 8, 0),
(199, 20, '2026-11-12', 8, 0),
(200, 20, '2026-11-13', 8, 0);

INSERT IGNORE INTO PerformanceReview (ReviewID, EmployeeID, ReviewerID, ReviewDate, Rating, Comments) VALUES
(1, 10, 2, '2025-12-15', 4, 'Consistent output and good safety record.'),
(2, 11, 2, '2025-12-15', 3, 'Meets expectations; improve documentation.'),
(3, 13, 3, '2025-12-16', 5, 'Leads quality audits proactively.'),
(4, 15, 4, '2025-12-18', 4, 'Reliable shift lead.'),
(5, 18, 5, '2025-12-18', 3, 'Needs more cross-training.'),
(6, 20, 6, '2025-12-19', 4, 'Strong teamwork.'),
(7, 10, 2, '2026-11-20', 4, 'Mid-cycle review: steady improvement.'),
(8, 13, 3, '2026-11-21', 5, 'Continues to exceed targets.'),
(9, 15, 4, '2026-11-24', 3, 'Productivity dipped this quarter.'),
(10, 2, 1, '2026-11-26', 4, 'Strong plant leadership.'),
(11, 19, 5, '2025-12-21', 4, 'Good work.'),
(12, 16, 4, '2025-12-21', 4, 'Reliable.');

CREATE OR REPLACE VIEW DepartmentHeadcount AS
SELECT d.DepartmentID, d.DepartmentName, COUNT(e.EmployeeID) AS Headcount
FROM Department d LEFT JOIN Employee e ON d.DepartmentID=e.DepartmentID
GROUP BY d.DepartmentID,d.DepartmentName;
CREATE OR REPLACE VIEW EmployeeReporting AS
SELECT e.EmployeeID, CONCAT(e.FirstName,' ',e.LastName) AS EmployeeName,
       CONCAT(m.FirstName,' ',m.LastName) AS ManagerName
FROM Employee e LEFT JOIN Employee m ON e.ManagerID=m.EmployeeID;
DELIMITER $$
CREATE PROCEDURE IF NOT EXISTS MonthlyHours(IN p_year INT, IN p_month INT)
BEGIN
    SELECT e.EmployeeID, e.FirstName, COALESCE(SUM(t.HoursWorked),0) AS TotalHours,
           COALESCE(SUM(t.OvertimeHours),0) AS OvertimeHours
    FROM Employee e LEFT JOIN Timesheet t ON e.EmployeeID=t.EmployeeID
      AND YEAR(t.WorkDate)=p_year AND MONTH(t.WorkDate)=p_month
    GROUP BY e.EmployeeID,e.FirstName;
END$$
CREATE FUNCTION IF NOT EXISTS LeaveDays(p_start DATE,p_end DATE) RETURNS INT
DETERMINISTIC NO SQL
BEGIN
    RETURN DATEDIFF(p_end,p_start)+1;
END$$
DELIMITER ;
SELECT * FROM DepartmentHeadcount ORDER BY Headcount DESC;
SELECT * FROM EmployeeReporting;
SELECT * FROM LeaveRequest WHERE Status='Approved' AND CURDATE() BETWEEN StartDate AND EndDate;
SELECT e.DepartmentID, AVG(t.OvertimeHours) AS AverageOvertime FROM Timesheet t JOIN Employee e ON t.EmployeeID=e.EmployeeID GROUP BY e.DepartmentID;
SELECT EmployeeID, AVG(Rating) AS AverageRating FROM PerformanceReview GROUP BY EmployeeID ORDER BY AverageRating DESC LIMIT 5;
SELECT e.ManagerID,l.* FROM LeaveRequest l JOIN Employee e ON l.EmployeeID=e.EmployeeID WHERE l.Status='Pending';
SELECT DepartmentID,MIN(Salary),MAX(Salary),AVG(Salary) FROM Employee GROUP BY DepartmentID;
CALL MonthlyHours(2026,11);
SELECT LeaveDays('2026-12-01','2026-12-03') AS Days;
