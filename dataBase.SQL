CREATE DATABASE studentBody;

CREATE TABLE registeredUsers(
    AccountID int PRIMARY KEY,
    LastName varChar(255) NOT NULL,
    FirstName varChar(255),
    Email varChar(255) NOT NULL,
    Verification BOOLEAN
);

INSERT INTO registeredUsers
VALUES (AccountID, LastName, FirstName, Emai, Verification);

DELETE FROM registeredUsers WHERE AccountID = ' ';

