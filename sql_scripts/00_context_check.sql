-- Read-only starting point: run in your Snowflake SQL editor.
-- Records the session context before environment setup.
-- This script has not yet been executed or validated in Snowflake.
SELECT
    CURRENT_ROLE()      AS current_role_name,
    CURRENT_WAREHOUSE() AS current_warehouse_name,
    CURRENT_DATABASE()  AS current_database_name,
    CURRENT_SCHEMA()    AS current_schema_name;
