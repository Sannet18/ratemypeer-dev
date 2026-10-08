CREATE DATABASE studentBody;

CREATE TABLE registeredUsers(
    AccountID int PRIMARY KEY,
    LastName varChar(255) NOT NULL,
    FirstName varChar(255),
    Email varChar(255) NOT NULL
);

INSERT INTO registeredUsers
VALUES (AccountID, LastName, FirstName, Email);

DELETE FROM registeredUsers WHERE AccountID = ' ';