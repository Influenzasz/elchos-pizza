-- =============================================================================
-- Elcho's Pizza Enterprise Suite - PostgreSQL 16 Production Schema (DDL)
-- СУБД: PostgreSQL 16.6 (UTF8, ACID, B-Tree индексы, внешние ключи)
-- =============================================================================

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    password TEXT NOT NULL,
    fullname TEXT NOT NULL,
    address TEXT,
    role TEXT NOT NULL DEFAULT 'Client',
    createdat TEXT NOT NULL,
    lastlogin TEXT,
    isactive INTEGER NOT NULL DEFAULT 1,
    bonusbalance DOUBLE PRECISION NOT NULL DEFAULT 300.0
);

CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    icon TEXT,
    slug TEXT,
    displayorder INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS pizzasizes (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    diameter INTEGER NOT NULL,
    multiplier DOUBLE PRECISION NOT NULL,
    weightgrams INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS doughtypes (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    priceadd DOUBLE PRECISION NOT NULL DEFAULT 0.0
);

CREATE TABLE IF NOT EXISTS toppings (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    price DOUBLE PRECISION NOT NULL,
    weightgrams INTEGER NOT NULL,
    category TEXT,
    imageurl TEXT,
    isavailable INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    categoryid INTEGER NOT NULL REFERENCES categories(id),
    name TEXT NOT NULL,
    description TEXT,
    imageurl TEXT,
    baseprice DOUBLE PRECISION NOT NULL,
    badge TEXT,
    ispizza INTEGER NOT NULL DEFAULT 0,
    calories INTEGER,
    weightgrams INTEGER,
    isavailable INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS inventory (
    id SERIAL PRIMARY KEY,
    ingredientname TEXT NOT NULL,
    unit TEXT NOT NULL,
    currentstock DOUBLE PRECISION NOT NULL,
    minstock DOUBLE PRECISION NOT NULL,
    costperunit DOUBLE PRECISION NOT NULL,
    lastrestocked TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    ordernumber TEXT UNIQUE NOT NULL,
    ordertype TEXT NOT NULL DEFAULT 'Delivery',
    userid INTEGER REFERENCES users(id),
    customername TEXT NOT NULL,
    customerphone TEXT NOT NULL,
    deliveryaddress TEXT,
    comment TEXT,
    paymentmethod TEXT NOT NULL,
    paymentstatus TEXT NOT NULL DEFAULT 'Pending',
    totalamount DOUBLE PRECISION NOT NULL,
    discountamount DOUBLE PRECISION NOT NULL DEFAULT 0,
    promocode TEXT,
    status TEXT NOT NULL DEFAULT 'Created',
    createdat TEXT NOT NULL,
    cookingstartedat TEXT,
    readyat TEXT,
    deliveredat TEXT,
    courierid INTEGER REFERENCES users(id),
    tablenumber INTEGER
);

CREATE TABLE IF NOT EXISTS orderitems (
    id SERIAL PRIMARY KEY,
    orderid INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    productid INTEGER NOT NULL REFERENCES products(id),
    productname TEXT NOT NULL,
    sizename TEXT,
    doughname TEXT,
    selectedtoppings TEXT,
    quantity INTEGER NOT NULL DEFAULT 1,
    unitprice DOUBLE PRECISION NOT NULL,
    totalprice DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS promocodes (
    id SERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    discountpercent INTEGER NOT NULL,
    minorderamount DOUBLE PRECISION NOT NULL,
    isactive INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS activitylogs (
    id SERIAL PRIMARY KEY,
    userid INTEGER,
    username TEXT,
    action TEXT NOT NULL,
    details TEXT,
    ipaddress TEXT,
    timestamp TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cashiershifts (
    id SERIAL PRIMARY KEY,
    cashierid INTEGER,
    cashiername TEXT NOT NULL,
    openedat TEXT NOT NULL,
    closedat TEXT,
    initialcash DOUBLE PRECISION NOT NULL DEFAULT 0,
    cashsales DOUBLE PRECISION NOT NULL DEFAULT 0,
    cardsales DOUBLE PRECISION NOT NULL DEFAULT 0,
    sbpsales DOUBLE PRECISION NOT NULL DEFAULT 0,
    totalorders INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'Open'
);

CREATE TABLE IF NOT EXISTS customerreviews (
    id SERIAL PRIMARY KEY,
    orderid INTEGER,
    ordernumber TEXT,
    customername TEXT NOT NULL,
    rating INTEGER NOT NULL,
    comment TEXT,
    createdat TEXT NOT NULL,
    isapproved INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS useraddresses (
    id SERIAL PRIMARY KEY,
    userid INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    label TEXT NOT NULL DEFAULT 'Дом',
    address TEXT NOT NULL,
    entrance TEXT,
    floor TEXT,
    apartment TEXT,
    intercom TEXT,
    isdefault INTEGER NOT NULL DEFAULT 0,
    createdat TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bonustransactions (
    id SERIAL PRIMARY KEY,
    userid INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    orderid INTEGER,
    delta DOUBLE PRECISION NOT NULL,
    reason TEXT NOT NULL,
    createdat TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_userid ON orders(userid);
CREATE INDEX IF NOT EXISTS idx_orders_createdat ON orders(createdat);
CREATE INDEX IF NOT EXISTS idx_orderitems_orderid ON orderitems(orderid);
CREATE INDEX IF NOT EXISTS idx_products_categoryid ON products(categoryid);
CREATE INDEX IF NOT EXISTS idx_useraddresses_userid ON useraddresses(userid);
CREATE INDEX IF NOT EXISTS idx_bonustx_userid ON bonustransactions(userid);
