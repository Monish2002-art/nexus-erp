from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import reduce


@dataclass
class Money:
    amount: float

    def __add__(self, other):
        if isinstance(other, Money):
            return Money(self.amount + other.amount)
        return Money(self.amount + float(other))

    def __sub__(self, other):
        if isinstance(other, Money):
            return Money(self.amount - other.amount)
        return Money(self.amount - float(other))

    def __str__(self):
        return f"{self.amount:.2f}"


class Person(ABC):
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def describe(self):
        pass


class Employee(Person):
    company_share = "Nexus ERP"

    def __init__(self, name, employee_code, base_salary):
        super().__init__(name)
        self.employee_code = employee_code
        self.base_salary = base_salary
        self.__performance = 0

    @property
    def performance(self):
        return self.__performance

    @performance.setter
    def performance(self, value):
        self.__performance = max(0, min(100, value))

    def describe(self):
        return f"{self.employee_code}: {self.name}"


class Manager(Employee):
    def __init__(self, name, employee_code, base_salary, department):
        super().__init__(name, employee_code, base_salary)
        self.department = department

    def describe(self):
        return f"Manager {super().describe()} - {self.department}"


class TechnicalEmployee(Employee):
    def __init__(self, name, employee_code, base_salary):
        super().__init__(name, employee_code, base_salary)


class ReportingManager(Manager):
    def describe(self):
        return f"Reporting {super().describe()}"


class Auditable:
    def audit_name(self):
        return f"AUDIT:{self.name}"


class CombinedCapabilityManager(Auditable, Manager):
    pass


def sum_money(values):
    return reduce(lambda total, value: total + value, values, Money(0))
