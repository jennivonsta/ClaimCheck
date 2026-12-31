-- Entirely fictional. The billed amount in this demo has exactly two payers.
CREATE TABLE plans (id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE claims (
  id TEXT PRIMARY KEY, plan TEXT NOT NULL REFERENCES plans(id),
  billed INTEGER NOT NULL CHECK(billed >= 0),
  patient INTEGER NOT NULL CHECK(patient >= 0),
  insurer INTEGER NOT NULL CHECK(insurer >= 0)
);
INSERT INTO plans VALUES ('A','Aspen'), ('B','Birch');
-- All amounts in cents.
INSERT INTO claims VALUES
 ('RX-101','A',8400,1400,7000),
 ('RX-102','A',12500,2500,10000),
 ('RX-103','B',4500,3000,1500),
 ('RX-104','A',6720,3360,3360),
 ('RX-105','B',18200,3200,15000),
 ('RX-106','B',5100,1000,4100),
 ('RX-107','A',9875,4938,4937),
 ('RX-108','B',7625,5625,2000);
