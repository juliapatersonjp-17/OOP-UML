from abc import ABC, abstractmethod
from datetime import date

class Bank:
    def __init__(self, name):
        self._name = name
    
    @property
    def name(self):
        return self._name

class Person:
    def __init__(self, name, address):
        self._name = name  
        self.address = address
        self._accounts = []

    @property
    def name(self):
        return self._name
    @property
    def address(self):
        return self._address
    @property
    def accounts(self):
        return self._accounts.copy()
    
    @address.setter
    def address(self, value):
         if value == "":
            raise ValueError("Adresse darf nicht leer sein")
         self._address = value
    
    def add_account(self, new):
         if new in self._accounts:
            raise ValueError("Das Konto ist bereits hinzugefügt")
         else:
            self._accounts.append(new)

    def remove_account(self, target):
        if target not in self._accounts:
            raise ValueError("Konto konnte nicht gefunden werden.")
        self._accounts.remove(target)
        
        
class Account(ABC):
    def __init__(self, account_number, holder):
        self._account_number = account_number
        self._balance = 0.0
        self._holder = holder
    
    def _validate_amount(self,amount):
        if amount <= 0:
            raise ValueError("Betrag muss höher als Null sein.")


    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass 

    def transfer(self, target, amount):
        self.withdraw(amount)
        target.deposit(amount)



    @property
    def account_number(self):
        return self._account_number

    @property
    def holder(self):
        return self._holder

    @property
    def balance(self):
        return self._balance

class CheckingAccount(Account):
    def __init__(self, account_number, holder, overdraft_limit=500):
        super().__init__(account_number, holder)
        if overdraft_limit < 0: 
            raise ValueError("Dispo darf nicht negativ sein.")
        self._overdraft_limit = overdraft_limit
    
    def deposit(self,amount):
        self._validate_amount(amount)
        self._balance += amount 
    
    def withdraw(self,amount):
        self._validate_amount(amount)
        if self._balance + self._overdraft_limit < amount:
            raise ValueError("Konto ist nicht ausreichend gedeckt.")
        self._balance -= amount

class SavingsAccount(Account):
    def __init__(self, account_number, holder, interest_rate=0.002):
        super().__init__(account_number, holder)
        if not -0.02 <= interest_rate <= 0.02:
            raise ValueError("Zinssatz nicht im erwarteten Bereich")
        self._interest_rate = interest_rate
        self._last_interest_date = None
    
    def apply_monthly_interest(self):
        today = date.today()
        monthly_interest = self._balance * self._interest_rate
        if self._last_interest_date is not None and (self._last_interest_date.month, self._last_interest_date.year) == (today.month, today.year):
            raise ValueError("Diessen Monat wurden schon Zinsen gebucht")
        self._balance += monthly_interest
        self._last_interest_date = today

    
    def deposit(self, amount):
        self._validate_amount(amount)
        self._balance += amount
    
    def withdraw(self, amount):
        self._validate_amount(amount)
        if self._balance < amount:
            raise ValueError("Konto ist nicht ausreichend gedeckt")
        self._balance -= amount



# ---------- Tests ----------
meine_bank = Bank("Sparkasse")
julia = Person("Julia", "Hamburg")

giro = CheckingAccount("DE001", meine_bank)
spar = SavingsAccount("DE002", meine_bank)

# Person + echte Konten
julia.add_account(giro)
julia.add_account(spar)
print(len(julia.accounts))      # erwartet: 2

# Dispo
giro.deposit(100)
giro.withdraw(600)
print(giro.balance)             # erwartet: -500.0

# Zinsen
spar.deposit(1000)
spar.apply_monthly_interest()
print(spar.balance)             # erwartet: 1002.0

# Überweisung
giro.deposit(700)
giro.transfer(spar, 200)
print(giro.balance)             # erwartet: 0.0
print(spar.balance)             # erwartet: 1202.0

# Konto entfernen
julia.remove_account(giro)
print(len(julia.accounts))      # erwartet: 1

test = SavingsAccount("DE010", meine_bank)
test.deposit(100)
test.apply_monthly_interest()
print(test.balance)
# test.apply_monthly_interest()

# julia.add_account(spar)                  # doppeltes Konto
# julia.remove_account(giro)               # Konto nicht vorhanden
# giro.withdraw(501)                       # über Dispo
# giro.deposit(0)                          # Betrag 0
# Account("DE999", meine_bank)             # abstrakte Klasse
# SavingsAccount("DE004", meine_bank, 2)   # Zins-Tippfehler
# Person("Max", "")                        # leere Adresse

