#---------------------------------------------------------------------
#1) Make sure your pg is running
#---------------------------------------------------------------------

#---------------------------------------------------------------------
#2) Open the dbweaver / pgAdmin - make sure the table is created

""" CREATE TABLE invoices (
invoice_id VARCHAR(20) PRIMARY KEY,
vendor VARCHAR(100) NOT NULL,
amount NUMERIC(12, 2) NOT NULL,
status VARCHAR(30) NOT NULL,
approval VARCHAR(30) NOT NULL
); """

#---------------------------------------------------------------------

""" INSERT INTO invoices (
    invoice_id, vendor, amount,
    status, approval
)
VALUES (
'INV-101', 'ABC Ltd', 85000.00,
    'PENDING', 'MANAGER_REVIEW'
); """

#---------------------------------------------------------------------


#---------------------------------------------------------------------
""" 3) create db folder within day4 

// write a code to connect to db and query the records """
#---------------------------------------------------------------------


#---------------------------------------------------------------------
""" 4) insert a new record 

// write the insert query to confirm it worked
// manual or query through previous code  """
#---------------------------------------------------------------------