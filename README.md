
# WorkHub – Employee and HR Management System

### Hexaware Incremental Capstone Project | Python Track

**Developed by:** Jayasree R

![Python](https://img.shields.io/badge/Python-3.13-blue)
![MySQL](https://img.shields.io/badge/Database-MySQL-orange)
![Testing](https://img.shields.io/badge/Testing-Pytest-green)
![Agile](https://img.shields.io/badge/Agile-Scrum-blueviolet)
![Jira](https://img.shields.io/badge/Management-Jira-blue)

---

## 1. Project Overview

WorkHub is a console-based Employee and HR Management System developed using Python and MySQL as part of the Hexaware Incremental Capstone Project.

The application provides a centralized platform for managing employee records, departments, manufacturing plants, leave requests, timesheets and performance reviews.

The project demonstrates database management, object-oriented programming, collections, exception handling, concurrent programming, database connectivity and automated unit testing.

---

## 2. Problem Statement

Ferrovia Industrial Group is a manufacturing organization with 1,200 employees across four plants. Employee records, leave requests, payroll inputs and performance reviews are managed using paper forms and shared Excel files.

This manual approach creates difficulties in maintaining accurate employee information, calculating leave balances, preparing payroll inputs and monitoring employee performance.

WorkHub addresses these challenges through a centralized database and a menu-driven application that simplifies HR operations and improves data consistency.

---

## 3. Project Objectives

- Centralize employee and organizational information.
- Simplify employee leave management.
- Automate timesheet and payroll input calculations.
- Maintain employee reporting hierarchies.
- Manage employee performance reviews.
- Generate useful HR reports.
- Maintain data integrity using database constraints.
- Handle invalid inputs using custom exceptions.
- Verify application functionality using automated testing.
- Follow Agile development through four incremental sprints.

---

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| MySQL | Relational database management |
| MySQL Connector/Python | Database connectivity |
| SQL | Database queries and operations |
| OOP | Entity modelling and code reusability |
| ABC | Abstract service interfaces |
| ConfigParser | Database configuration |
| Concurrent Futures | Concurrent task execution |
| Pytest | Automated testing |
| Unittest Mock | Mocking database dependencies |
| Jira | Agile project management |
| Git and GitHub | Version control |
| VS Code | Development environment |

---

## 5. Application Architecture

WorkHub follows a layered application architecture that separates user interaction, business logic, database operations and configuration.

```mermaid
flowchart TD
    A[User] --> B[Console Main Module]
    B --> C[Service Interfaces]
    C --> D[Service Implementation]
    D --> E[Entity Classes]
    D --> F[Database Context]
    F --> G[DBConnection]
    G --> H[(WorkHubDB - MySQL)]
    I[PropertyUtil] --> G
    J[Custom Exceptions] --> D
    D --> K[Report Generator]
    L[Unit Tests] --> D
    L --> E
```

### Architecture Layers

| Layer | Responsibility |
|---|---|
| Entity | Represents business objects and domain rules |
| DAO | Service interfaces and database operations |
| Exception | Custom application exceptions |
| Util | Configuration and database connectivity |
| Main | Menu-driven console interaction |
| Tests | Automated testing and validation |
| SQL | Database schema and sample records |

---

## 6. Project Structure

```text
WorkHub/
│
├── entity/
│   ├── Employee
│   ├── Manager
│   ├── Department
│   ├── Plant
│   ├── LeaveRequest
│   ├── Timesheet
│   ├── PerformanceReview
│   └── PayrollRecord
│
├── dao/
│   ├── Service Interfaces
│   ├── Employee Service
│   ├── Department Service
│   ├── Plant Service
│   ├── Leave Request Service
│   ├── Timesheet Service
│   └── Performance Review Service
│
├── exception/
│   └── Custom Exceptions
│
├── util/
│   ├── PropertyUtil
│   ├── DBConnection
│   └── DatabaseContext
│
├── main/
│   ├── main_module.py
│   └── domain_demo.py
│
├── config/
│   └── Database Configuration
│
├── sql/
│   └── workhub_schema.sql
│
├── tests/
│   └── Automated Test Cases
│
├── report_generator.py
├── concurrency_scenarios.py
├── requirements.txt
├── WorkHub_ER.png
├── Jira-1.png
├── Jira-2.png
└── README.md
```

---

## 7. Database Design

**Database Name:** WorkHubDB

The database contains six main tables for storing employee information and HR operations.

| Table | Primary Key | Purpose |
|---|---|---|
| Employee | EmployeeID | Employee personal and employment details |
| Department | DepartmentID | Department information |
| Plant | PlantID | Manufacturing plant information |
| LeaveRequest | LeaveID | Employee leave requests |
| Timesheet | TimesheetID | Working hours and overtime |
| PerformanceReview | ReviewID | Employee performance ratings |

### Entity Relationship Diagram

![WorkHub Entity Relationship Diagram](WorkHub_ER.png)

### Database Relationships

- One employee can have multiple leave requests.
- One employee can have multiple timesheets.
- One employee can have multiple performance reviews.
- DepartmentID identifies an employee's department.
- PlantID identifies the plant associated with a department.
- ManagerID identifies an employee's reporting manager.
- ReviewerID identifies the employee conducting a performance review.

The three explicitly required foreign-key relationships connect LeaveRequest, Timesheet and PerformanceReview to Employee.

### Database Attributes

#### Employee

| Column | Data Type | Constraint |
|---|---|---|
| EmployeeID | INT | Primary Key, Auto Increment |
| FirstName | VARCHAR(50) | Employee first name |
| LastName | VARCHAR(50) | Employee last name |
| Email | VARCHAR(100) | Unique |
| DepartmentID | INT | Department reference |
| ManagerID | INT | Manager reference |
| HireDate | DATE | Joining date |
| Salary | DECIMAL(12,2) | Non-negative |

#### Department

| Column | Data Type | Constraint |
|---|---|---|
| DepartmentID | INT | Primary Key |
| DepartmentName | VARCHAR(100) | Department name |
| PlantID | INT | Plant reference |

#### Plant

| Column | Data Type | Constraint |
|---|---|---|
| PlantID | INT | Primary Key |
| PlantName | VARCHAR(100) | Plant name |
| City | VARCHAR(50) | Plant location |

#### LeaveRequest

| Column | Data Type | Constraint |
|---|---|---|
| LeaveID | INT | Primary Key |
| EmployeeID | INT | Foreign Key |
| LeaveType | VARCHAR(30) | Leave category |
| StartDate | DATE | Leave starting date |
| EndDate | DATE | Leave ending date |
| Status | VARCHAR(20) | Default Pending |

#### Timesheet

| Column | Data Type | Constraint |
|---|---|---|
| TimesheetID | INT | Primary Key |
| EmployeeID | INT | Foreign Key |
| WorkDate | DATE | Working date |
| HoursWorked | DECIMAL(4,2) | Non-negative |
| OvertimeHours | DECIMAL(4,2) | Default 0 |

#### PerformanceReview

| Column | Data Type | Constraint |
|---|---|---|
| ReviewID | INT | Primary Key |
| EmployeeID | INT | Foreign Key |
| ReviewerID | INT | Reviewer reference |
| ReviewDate | DATE | Review date |
| Rating | INT | Between 1 and 5 |
| Comments | VARCHAR(500) | Review feedback |

---

## 8. Functional Modules

### Employee Management

- Add employee records.
- View employee details.
- Retrieve all employees.
- Update employee information.
- Delete employee records.
- Maintain employee reporting hierarchy.
- Validate employee salary and manager details.

### Department Management

- Add departments.
- Retrieve department information.
- Update department details.
- Delete departments.
- Calculate department headcount.

### Plant Management

- Add manufacturing plants.
- View plant information.
- Update plant details.
- Delete plant records.
- Maintain organizational locations.

### Leave Management

- Submit employee leave requests.
- Approve or reject leave requests.
- Calculate leave duration.
- Validate leave dates.
- Prevent overlapping approved leave requests.
- Check available leave balances.

### Timesheet Management

- Record employee working hours.
- Maintain daily timesheets.
- Calculate overtime.
- Retrieve and update timesheet records.
- Validate working hours.
- Generate payroll inputs.

### Performance Review Management

- Record employee performance reviews.
- Maintain reviewer information.
- Validate performance ratings.
- Update review comments.
- Retrieve employee performance history.

### Payroll Calculations

- Calculate gross pay.
- Calculate deductions.
- Calculate net pay.
- Aggregate employee payroll inputs.

```text
Net Pay = Gross Pay - Deductions
```

---

## 9. Object-Oriented Programming

The application uses object-oriented programming to organize business entities and maintain reusable code.

### Encapsulation

Entity attributes are accessed through controlled properties and methods. Validation prevents invalid values from being assigned.

### Inheritance

The Manager class extends the Employee class and provides additional managerial responsibilities.

### Polymorphism

Common methods can provide different behavior depending on the entity or service implementation.

### Abstraction

Abstract base classes define service contracts and separate service requirements from their implementation.

### Composition

Business entities maintain relationships with other objects, such as employees associated with departments and leave requests.

```mermaid
classDiagram
    Employee <|-- Manager
    Department o-- Employee
    Employee "1" --> "*" LeaveRequest
    Employee "1" --> "*" Timesheet
    Employee "1" --> "*" PerformanceReview
    PayrollRecord --> Employee
```

---

## 10. Business Rules and Validation

| Module | Business Rule |
|---|---|
| Employee | Salary cannot be negative |
| Employee | An employee cannot be their own manager |
| Leave | End date cannot be before start date |
| Leave | Approved leave periods cannot overlap |
| Leave | Requested leave cannot exceed available balance |
| Timesheet | Working hours must be valid and cannot exceed 24 hours per day |
| Performance Review | Rating must be between 1 and 5 |
| Payroll | Net pay equals gross pay minus deductions |
| Database | Primary keys must be unique |
| Database | Foreign-key relationships must remain valid |

---

## 11. Service Interfaces

The DAO layer provides service contracts for the six major database entities.

| Interface | Implementation |
|---|---|
| IEmployeeService | EmployeeService |
| IDepartmentService | DepartmentService |
| IPlantService | PlantService |
| ILeaveRequestService | LeaveRequestService |
| ITimesheetService | TimesheetService |
| IPerformanceReviewService | PerformanceReviewService |

Each service provides standard CRUD operations.

- Create records
- Retrieve individual records
- Retrieve all records
- Update records
- Delete records

Database operations use parameterized SQL statements to reduce SQL injection risks.

---

## 12. Report Generation

The ReportGenerator module processes collections of employee and HR data.

| Report | Description |
|---|---|
| Department Headcount | Groups employees by department |
| Employees on Leave Today | Identifies employees currently on approved leave |
| Average Overtime | Calculates average overtime by department |
| Top-Rated Employees | Ranks employees using average review ratings |
| Pending Leave Approvals | Retrieves pending requests for a manager |
| Salary Distribution | Calculates minimum, maximum and average salary by department |

Python collections, filtering, grouping, sorting and aggregation are used for report generation.

---

## 13. Concurrent Programming

Concurrent programming is used to demonstrate the execution of independent HR operations.

The concurrency scenarios include:

1. Parallel monthly payroll calculation.
2. Bulk employee leave balance recalculation.
3. Performance review reminder processing.
4. Concurrent HR dashboard data loading.

Python's concurrent futures and thread pools are used to demonstrate parallel task execution.

Execution timestamps can be used to compare sequential and concurrent processing.

---

## 14. Exception Handling

Custom exceptions and validation are used to handle invalid operations and business-rule violations.

The application addresses scenarios such as:

- Invalid employee details.
- Invalid leave dates.
- Insufficient leave balance.
- Overlapping leave requests.
- Invalid timesheet hours.
- Invalid performance ratings.
- Database connection failures.
- Missing records.
- Invalid console inputs.

The console module displays meaningful error messages instead of exposing unnecessary internal error details.

---

## 15. Database Connectivity

The database connectivity layer connects the Python application with MySQL.

### PropertyUtil

Reads database configuration values from the settings file.

### DBConnection

Establishes and manages the MySQL database connection.

### DatabaseContext

Handles SQL execution, database interactions and transaction management.

```mermaid
flowchart LR
    A[Configuration File] --> B[PropertyUtil]
    B --> C[DBConnection]
    C --> D[DatabaseContext]
    D --> E[(MySQL Database)]
    F[DAO Services] --> D
```

Database credentials should be maintained in local configuration files and should not be exposed in public repositories.

---

## 16. Installation and Setup

### Prerequisites

- Python 3.13
- MySQL Server
- MySQL Workbench
- Git
- VS Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/JAYASREE24032006/Incremental_Capstone_Hexaware_WORKHUB.git
```

### Step 2: Open the Project

```bash
cd Incremental_Capstone_Hexaware_WORKHUB
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

If required, install the main dependencies individually:

```bash
pip install mysql-connector-python pytest pytest-cov
```

### Step 5: Set Up the Database

1. Open MySQL Workbench.
2. Connect to the local MySQL server.
3. Open the SQL script available in the sql folder.
4. Execute the database creation and sample data statements.
5. Verify the WorkHubDB database.

```sql
USE WorkHubDB;

SHOW TABLES;

SELECT * FROM Employee;
```

### Step 6: Configure Database Credentials

Update the existing database configuration file with your local MySQL credentials.

Example configuration:

```ini
[database]
host=localhost
port=3306
database=WorkHubDB
user=root
password=YOUR_MYSQL_PASSWORD
```

Retain the configuration section and key names expected by the project's PropertyUtil implementation.

### Step 7: Run the Application

Execute the following command from the project root:

```bash
python -m main.main_module
```

### Step 8: Run the Domain Demonstration

```bash
python -m main.domain_demo
```

---

## 17. Application Workflow

```mermaid
flowchart TD
    A[Start Application] --> B[Load Database Configuration]
    B --> C[Connect to MySQL]
    C --> D[Display Main Menu]
    D --> E[Select HR Module]
    E --> F[Enter Required Details]
    F --> G[Validate Input]
    G --> H{Valid Input?}
    H -->|Yes| I[Execute Service Operation]
    H -->|No| J[Display Error Message]
    I --> K[Perform Database Operation]
    K --> L[Display Result]
    L --> D
    J --> D
    D -->|Exit| M[Close Application]
```

---

## 18. Unit Testing

Automated testing is performed using Pytest and mocking to verify business rules and application behavior.

### Testing Areas

| Test Area | Description |
|---|---|
| Entity Testing | Validate entity properties and methods |
| Employee Testing | Validate salary and manager rules |
| Leave Testing | Validate leave dates and approval rules |
| Timesheet Testing | Validate working hours |
| Performance Testing | Validate review ratings |
| Payroll Testing | Verify net pay calculations |
| Report Testing | Verify grouping and aggregation |
| DAO Testing | Verify service and database interactions |
| Exception Testing | Verify invalid input handling |
| Integration Testing | Verify database-dependent operations |

### Execute Tests

```bash
python -m pytest -v
```

### Execute Tests with Coverage

```bash
python -m pytest --cov=. --cov-report=term-missing
```

### Recorded Test Results

| Test Result | Count |
|---|---:|
| Passed | 60 |
| Skipped | 7 |
| Subtests Passed | 16 |

The skipped tests include database-dependent scenarios that require a working local MySQL connection. Full integration verification requires executing these tests with valid database credentials.

---

## 19. Agile Project Management

WorkHub follows the Agile Scrum methodology with four incremental development sprints.

Jira is used to organize epics, user stories, tasks, priorities, sprint dates and story point estimates.

### Jira Project Information

| Field | Details |
|---|---|
| Project Name | WorkHub |
| Project Key | WH |
| Methodology | Agile Scrum |
| Project Type | Team-managed Software Project |
| Planned Sprints | 4 |
| Planned Epics | 4 |
| Planned User Stories | 4 |
| Planned Tasks | 30 |
| Planned Task Story Points | 101 |
| Priorities | High and Medium |
| Assignee | Jayasree R |

### Jira Dashboard

![WorkHub Jira Dashboard](Jira-1.png)

### Jira Work Item Details

![WorkHub Jira Work Items](Jira-2.png)

The images capture the initial Jira setup. The following tables describe the revised four-sprint development plan.

### Jira Project Link

[View WorkHub Jira Backlog](https://jayasree2403206.atlassian.net/jira/software/projects/WH/boards/36/backlog)

---

## 20. Sprint Planning

| Sprint | Duration | Focus Area | Tasks | Story Points |
|---|---|---|---:|---:|
| Sprint 1 | 15–19 Nov 2026 | Database Design | 6 | 16 |
| Sprint 2 | 20–25 Nov 2026 | Object-Oriented Programming | 5 | 19 |
| Sprint 3 | 26 Nov–1 Dec 2026 | Advanced Programming | 7 | 24 |
| Sprint 4 | 2–10 Dec 2026 | Integration and Testing | 12 | 42 |
| Total | 15 Nov–10 Dec 2026 | WorkHub Development | 30 | 101 |

---

## 21. Epic and User Story Details

| Epic ID | Epic Name | User Story |
|---|---|---|
| WH-1 | Database | US-01 |
| WH-2 | Object-Oriented Programming | US-02 |
| WH-3 | Advanced Programming | US-03 |
| WH-4 | Database Connectivity and Integration | US-04 |

### US-01: Validated Database

As an HR administrator, I want a validated relational database so that employee and organizational records remain consistent.

### US-02: Validated Domain Objects

As an HR user, I want validated employee objects so that invalid business information is rejected.

### US-03: HR Reports and Services

As a manager, I want automated HR reports and business operations so that I can make informed decisions.

### US-04: Tested Console Application

As an evaluator, I want a tested console application so that I can verify the project requirements.

---

## 22. Sprint 1 – Database Design

**Duration:** 15 November – 19 November 2026

**Sprint Goal:** Design and validate the WorkHub relational database.

| Task ID | Task | Points | Priority |
|---|---|---:|---|
| S1-T1 | Set up repository and project structure | 2 | High |
| S1-T2 | Design ER diagram | 3 | High |
| S1-T3 | Write DDL scripts | 5 | High |
| S1-T4 | Insert sample data | 2 | Medium |
| S1-T5 | Verify database schema and constraints | 3 | High |
| S1-T6 | Sprint review | 1 | Medium |
| | Total | 16 | |

### Deliverables

- WorkHubDB database.
- Six relational tables.
- Primary and foreign keys.
- Database constraints.
- Sample records.
- ER diagram.
- SQL scripts.

---

## 23. Sprint 2 – Object-Oriented Programming

**Duration:** 20 November – 25 November 2026

**Sprint Goal:** Develop validated Python entity classes and demonstrate object-oriented programming.

| Task ID | Task | Points | Priority |
|---|---|---:|---|
| S2-T1 | Create entity classes | 5 | High |
| S2-T2 | Build class hierarchy | 5 | High |
| S2-T3 | Implement business rules | 5 | High |
| S2-T4 | Create console domain demonstration | 3 | Medium |
| S2-T5 | Sprint review | 1 | Medium |
| | Total | 19 | |

### Deliverables

- Python entity classes.
- Encapsulation.
- Inheritance.
- Abstraction.
- Polymorphism.
- Domain validation.
- Console demonstration.

---

## 24. Sprint 3 – Advanced Programming

**Duration:** 26 November – 1 December 2026

**Sprint Goal:** Implement service contracts, collections, reports, exceptions and concurrent operations.

| Task ID | Task | Points | Priority |
|---|---|---:|---|
| S3-T1 | Define service interfaces | 3 | High |
| S3-T2 | Create custom exceptions | 3 | High |
| S3-T3 | Implement ReportGenerator | 5 | High |
| S3-T4 | Implement service rules using collections | 5 | High |
| S3-T5 | Implement concurrency scenarios | 5 | High |
| S3-T6 | Code review and refactoring | 2 | Medium |
| S3-T7 | Sprint review | 1 | Medium |
| | Total | 24 | |

### Deliverables

- Abstract service interfaces.
- Custom exceptions.
- Collection-based HR reports.
- Concurrent programming scenarios.
- Business-rule implementation.

---

## 25. Sprint 4 – Database Connectivity and Integration

**Duration:** 2 December – 10 December 2026

**Sprint Goal:** Integrate the application with MySQL, execute tests and prepare project documentation.

| Task ID | Task | Points | Priority |
|---|---|---:|---|
| S4-T1 | Create configuration and PropertyUtil | 2 | High |
| S4-T2 | Implement DBConnection | 2 | High |
| S4-T3 | Implement Employee and Department services | 5 | High |
| S4-T4 | Implement Plant and LeaveRequest services | 5 | High |
| S4-T5 | Implement Timesheet and PerformanceReview services | 5 | High |
| S4-T6 | Implement console MainModule | 5 | High |
| S4-T7 | Implement validation and exception handling | 3 | High |
| S4-T8 | Implement unit tests TC01–TC05 | 3 | High |
| S4-T9 | Implement unit tests TC06–TC10 | 3 | High |
| S4-T10 | Integration testing and bug fixing | 5 | High |
| S4-T11 | Prepare README documentation | 2 | Medium |
| S4-T12 | Final submission and demonstration | 2 | High |
| | Total | 42 | |

### Deliverables

- Database configuration.
- MySQL connectivity.
- CRUD service implementations.
- Menu-driven console application.
- Automated test cases.
- Test execution results.
- Project documentation.
- GitHub repository.

---

## 26. Definition of Ready

A work item is ready for development when:

- The requirement is clearly defined.
- Acceptance criteria are available.
- Dependencies are identified.
- Priority is assigned.
- Story points are estimated.
- The work item is assigned to a sprint.

## 27. Definition of Done

A work item is considered complete when:

- The required functionality is implemented.
- Business rules are validated.
- Relevant tests are executed successfully.
- Errors and exceptions are handled.
- Code is reviewed.
- Documentation is updated.
- Changes are committed to GitHub.

---

## 28. Sprint Ceremonies

| Ceremony | Purpose |
|---|---|
| Sprint Planning | Select tasks and define sprint goals |
| Daily Scrum | Discuss progress and identify blockers |
| Sprint Review | Demonstrate developed functionality |
| Sprint Retrospective | Identify improvements for subsequent sprints |
| Backlog Refinement | Review and prioritize upcoming tasks |

---

## 29. Key Learning Outcomes

- Relational database design.
- SQL constraints and CRUD operations.
- Python object-oriented programming.
- Abstract classes and service interfaces.
- Collections and data aggregation.
- Custom exception handling.
- Database configuration and connectivity.
- Concurrent programming.
- Automated unit testing and mocking.
- Agile Scrum and Jira project management.
- Git and GitHub version control.

---

## 30. Future Enhancements

- Web-based HR dashboard.
- Employee and administrator authentication.
- Role-based access control.
- Automated email notifications.
- Advanced payroll management.
- Attendance tracking.
- Export reports to PDF and Excel.
- Cloud database deployment.
- REST API integration.
- Real-time HR analytics.

---

## 31. Conclusion

WorkHub provides a centralized approach to employee and HR management using Python and MySQL. The application brings employee records, organizational information, leave requests, timesheets and performance reviews into a structured system.

The project demonstrates the practical application of database design, object-oriented programming, advanced Python concepts, database connectivity, exception handling and automated testing.

The four-sprint Agile development plan provides a structured approach to organizing the project from initial database design through application integration and testing.

---

## 32. Author

**Jayasree R**

Hexaware Incremental Capstone Project  
Python Track

- [GitHub Profile](https://github.com/JAYASREE24032006)
- [Project Repository](https://github.com/JAYASREE24032006/Incremental_Capstone_Hexaware_WORKHUB)
- [LinkedIn](https://www.linkedin.com/in/jayasree-r-0391962bb)

---

### WorkHub – Employee and HR Management System

Developed as part of the Hexaware Incremental Capstone Project.
