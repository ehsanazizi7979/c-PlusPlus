// Chapter 1, "Your First Bigger C++ Program" (p. 76-85) — the complete
// Employee Records System: Employee class + Database class + menu UI.
// The book splits this across module files (Employee.cppm, Employee.cpp,
// Database.cppm, Database.cpp, UserInterface.cpp). This live-demo adaptation
// combines them into one file and maps std::print/println to std::cout.
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace Records {
    const int DefaultStartingSalary { 30'000 };
    const int DefaultRaiseAndDemeritAmount { 1'000 };

    class Employee
    {
    public:
        Employee(const std::string& firstName, const std::string& lastName);
        void promote(int raiseAmount = DefaultRaiseAndDemeritAmount);
        void demote(int demeritAmount = DefaultRaiseAndDemeritAmount);
        void hire();  // Hires or rehires the employee
        void fire();  // Dismisses the employee
        void display() const;  // Prints employee info to console
        // Getters and setters
        void setFirstName(const std::string& firstName);
        const std::string& getFirstName() const;
        void setLastName(const std::string& lastName);
        const std::string& getLastName() const;
        void setEmployeeNumber(int employeeNumber);
        int getEmployeeNumber() const;
        void setSalary(int newSalary);
        int getSalary() const;
        bool isHired() const;

    private:
        std::string m_firstName;
        std::string m_lastName;
        int m_employeeNumber { -1 };
        int m_salary { DefaultStartingSalary };
        bool m_hired { false };
    };

    Employee::Employee(const std::string& firstName, const std::string& lastName)
        : m_firstName { firstName }, m_lastName { lastName }
    {
    }

    void Employee::promote(int raiseAmount)
    {
        setSalary(getSalary() + raiseAmount);
    }
    void Employee::demote(int demeritAmount)
    {
        setSalary(getSalary() - demeritAmount);
    }

    void Employee::hire() { m_hired = true; }
    void Employee::fire() { m_hired = false; }

    void Employee::display() const
    {
        std::cout << "Employee: " << getLastName() << ", " << getFirstName() << std::endl;
        std::cout << "---------------------" << std::endl;
        std::cout << (isHired() ? "Current Employee" : "Former Employee") << std::endl;
        std::cout << "Employee Number: " << getEmployeeNumber() << std::endl;
        std::cout << "Salary: $" << getSalary() << std::endl;
        std::cout << std::endl;
    }

    // Getters and setters
    void Employee::setFirstName(const std::string& firstName) { m_firstName = firstName; }
    const std::string& Employee::getFirstName() const { return m_firstName; }
    void Employee::setLastName(const std::string& lastName) { m_lastName = lastName; }
    const std::string& Employee::getLastName() const { return m_lastName; }
    void Employee::setEmployeeNumber(int employeeNumber) { m_employeeNumber = employeeNumber; }
    int Employee::getEmployeeNumber() const { return m_employeeNumber; }
    void Employee::setSalary(int salary) { m_salary = salary; }
    int Employee::getSalary() const { return m_salary; }
    bool Employee::isHired() const { return m_hired; }

    const int FirstEmployeeNumber { 1'000 };

    class Database
    {
    public:
        Employee& addEmployee(const std::string& firstName, const std::string& lastName);
        Employee& getEmployee(int employeeNumber);
        Employee& getEmployee(const std::string& firstName, const std::string& lastName);

        void displayAll() const;
        void displayCurrent() const;
        void displayFormer() const;

    private:
        std::vector<Employee> m_employees;
        int m_nextEmployeeNumber { FirstEmployeeNumber };
    };

    Employee& Database::addEmployee(const std::string& firstName, const std::string& lastName)
    {
        Employee theEmployee { firstName, lastName };
        theEmployee.setEmployeeNumber(m_nextEmployeeNumber++);
        theEmployee.hire();
        m_employees.push_back(theEmployee);
        return m_employees.back();
    }

    Employee& Database::getEmployee(int employeeNumber)
    {
        for (auto& employee : m_employees) {
            if (employee.getEmployeeNumber() == employeeNumber) {
                return employee;
            }
        }
        throw std::logic_error { "No employee found." };
    }

    Employee& Database::getEmployee(const std::string& firstName, const std::string& lastName)
    {
        for (auto& employee : m_employees) {
            if (employee.getFirstName() == firstName && employee.getLastName() == lastName) {
                return employee;
            }
        }
        throw std::logic_error { "No employee found." };
    }

    void Database::displayAll() const
    {
        for (const auto& employee : m_employees) { employee.display(); }
    }

    void Database::displayCurrent() const
    {
        for (const auto& employee : m_employees) {
            if (employee.isHired()) { employee.display(); }
        }
    }

    void Database::displayFormer() const
    {
        for (const auto& employee : m_employees) {
            if (!employee.isHired()) { employee.display(); }
        }
    }
}

using namespace std;
using namespace Records;

int displayMenu();
void doHire(Database& db);
void doFire(Database& db);
void doPromote(Database& db);

int main()
{
    Database employeeDB;
    bool done { false };
    while (!done) {
        int selection { displayMenu() };
        switch (selection) {
        case 0:
            done = true;
            break;
        case 1:
            doHire(employeeDB);
            break;
        case 2:
            doFire(employeeDB);
            break;
        case 3:
            doPromote(employeeDB);
            break;
        case 4:
            employeeDB.displayAll();
            break;
        case 5:
            employeeDB.displayCurrent();
            break;
        case 6:
            employeeDB.displayFormer();
            break;
        default:
            std::cerr << "Unknown command." << std::endl;
            break;
        }
    }
}

int displayMenu()
{
    int selection;
    std::cout << std::endl;
    std::cout << "Employee Database" << std::endl;
    std::cout << "---------------------" << std::endl;
    std::cout << "1) Hire a new employee" << std::endl;
    std::cout << "2) Fire an employee" << std::endl;
    std::cout << "3) Promote an employee" << std::endl;
    std::cout << "4) List all employees" << std::endl;
    std::cout << "5) List all current employees" << std::endl;
    std::cout << "6) List all former employees" << std::endl;
    std::cout << "0) Quit" << std::endl;
    std::cout << std::endl;
    std::cout << "---> ";
    std::cin >> selection;
    return selection;
}

void doHire(Database& db)
{
    string firstName;
    string lastName;
    std::cout << "First name? ";
    std::cin >> firstName;
    std::cout << "Last name? ";
    std::cin >> lastName;
    auto& employee { db.addEmployee(firstName, lastName) };
    std::cout << "Hired employee " << firstName << " " << lastName
              << " with employee number " << employee.getEmployeeNumber() << "." << std::endl;
}

void doFire(Database& db)
{
    int employeeNumber;
    std::cout << "Employee number? ";
    std::cin >> employeeNumber;
    try {
        auto& emp { db.getEmployee(employeeNumber) };
        emp.fire();
        std::cout << "Employee " << employeeNumber << " terminated." << std::endl;
    } catch (const std::logic_error& exception) {
        std::cerr << "Unable to terminate employee: " << exception.what() << std::endl;
    }
}

void doPromote(Database& db)
{
    int employeeNumber;
    std::cout << "Employee number? ";
    std::cin >> employeeNumber;
    int raiseAmount;
    std::cout << "How much of a raise? ";
    std::cin >> raiseAmount;
    try {
        auto& emp { db.getEmployee(employeeNumber) };
        emp.promote(raiseAmount);
    } catch (const std::logic_error& exception) {
        std::cerr << "Unable to promote employee: " << exception.what() << std::endl;
    }
}
