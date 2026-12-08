USE WAREHOUSE CRICKET_WH;

-- Refresh four clean tables from the current accepted raw revisions.
-- Rebuilding the small dataset also removes deliveries deleted by a revision.
CREATE OR REPLACE PROCEDURE CRICKET_DB.CLEAN.SP_LOAD_CLEAN()
RETURNS VARCHAR
LANGUAGE SQL
EXECUTE AS OWNER
AS
$$
BEGIN
    CREATE OR REPLACE TRANSIENT TABLE
    CRICKET_DB.CLEAN.MATCH_DETAIL_CLEAN
    COPY GRANTS AS
    SELECT
        MATCH_ID,
        INFO:match_type_number::INT AS MATCH_TYPE_NUMBER,
        INFO:event.name::STRING AS EVENT_NAME,
        COALESCE(
            INFO:event.match_number::STRING,
            INFO:event.stage::STRING,
            'NA'
        ) AS MATCH_STAGE,
        INFO:dates[0]::DATE AS MATCH_DATE,
        INFO:match_type::STRING AS MATCH_TYPE,
        INFO:season::STRING AS SEASON,
        INFO:gender::STRING AS GENDER,
        INFO:city::STRING AS CITY,
        INFO:venue::STRING AS VENUE,
        INFO:teams[0]::STRING AS TEAM_A,
        INFO:teams[1]::STRING AS TEAM_B,
        INFO:overs::INT AS SCHEDULED_OVERS,
        INFO:balls_per_over::INT AS BALLS_PER_OVER,
        INFO:toss.winner::STRING AS TOSS_WINNER,
        INFO:toss.decision::STRING AS TOSS_DECISION,
        INFO:outcome.winner::STRING AS MATCH_WINNER,
        INFO:outcome.by.runs::INT AS WIN_BY_RUNS,
        INFO:outcome.by.wickets::INT AS WIN_BY_WICKETS,
        COALESCE(
            INFO:outcome.result::STRING,
            CASE
                WHEN INFO:outcome.winner IS NOT NULL
                THEN 'WINNER DECLARED'
                ELSE 'UNKNOWN'
            END
        ) AS MATCH_RESULT,
        META:revision::INT AS SOURCE_REVISION,
        STG_FILE_NAME,
        LOADED_AT
    FROM CRICKET_DB.RAW.MATCH_LATEST_V;
    CREATE OR REPLACE TRANSIENT TABLE
    CRICKET_DB.CLEAN.PLAYER_CLEAN_TBL
    COPY GRANTS AS
    SELECT
        R.MATCH_ID,
        P.KEY::STRING AS TEAM_NAME,
        T.VALUE::STRING AS PLAYER_NAME,
        T.INDEX + 1 AS PLAYER_LIST_POSITION,
        GET(
            R.INFO:registry.people,
            T.VALUE::STRING
        )::STRING AS PLAYER_REGISTRY_ID,
        R.STG_FILE_NAME
    FROM CRICKET_DB.RAW.MATCH_LATEST_V R,
    LATERAL FLATTEN(
        INPUT => R.INFO:players
    ) P,
    LATERAL FLATTEN(
        INPUT => P.VALUE
    ) T;
    CREATE OR REPLACE TRANSIENT TABLE
    CRICKET_DB.CLEAN.DELIVERY_CLEAN_TBL
    COPY GRANTS AS
    SELECT
        R.MATCH_ID,
        I.INDEX + 1 AS INNINGS_NUMBER,
        I.VALUE:team::STRING AS BATTING_TEAM,
        CASE
            WHEN I.VALUE:team::STRING =
                 R.INFO:teams[0]::STRING
            THEN R.INFO:teams[1]::STRING
            WHEN I.VALUE:team::STRING =
                 R.INFO:teams[1]::STRING
            THEN R.INFO:teams[0]::STRING
        END AS BOWLING_TEAM,
        COALESCE(
            I.VALUE:super_over::BOOLEAN, FALSE
        ) AS IS_SUPER_OVER,
        O.VALUE:over::INT AS OVER_NUMBER,
        D.INDEX + 1 AS DELIVERY_NUMBER,
        D.VALUE:batter::STRING AS BATTER,
        D.VALUE:bowler::STRING AS BOWLER,
        D.VALUE:non_striker::STRING AS NON_STRIKER,
        D.VALUE:runs.batter::INT AS BATTER_RUNS,
        D.VALUE:runs.extras::INT AS EXTRA_RUNS,
        D.VALUE:runs.total::INT AS TOTAL_RUNS,
        COALESCE(
            D.VALUE:extras.wides::INT, 0
        ) AS WIDES,
        COALESCE(
            D.VALUE:extras.noballs::INT, 0
        ) AS NO_BALLS,
        COALESCE(
            D.VALUE:extras.byes::INT, 0
        ) AS BYES,
        COALESCE(
            D.VALUE:extras.legbyes::INT, 0
        ) AS LEG_BYES,
        COALESCE(
            D.VALUE:extras.penalty::INT, 0
        ) AS PENALTY_RUNS,
        CASE
            WHEN COALESCE(
                D.VALUE:extras.wides::INT, 0
            ) > 0
            OR COALESCE(
                D.VALUE:extras.noballs::INT, 0
            ) > 0
            THEN 0
            ELSE 1
        END AS LEGAL_BALL,
        D.VALUE:extras AS EXTRA_DETAILS,
        D.VALUE:wickets AS WICKET_DETAILS,
        COALESCE(
            ARRAY_SIZE(D.VALUE:wickets), 0
        ) AS DISMISSAL_EVENTS,
        GET(
            R.INFO:registry.people,
            D.VALUE:batter::STRING
        )::STRING AS BATTER_REGISTRY_ID,
        GET(
            R.INFO:registry.people,
            D.VALUE:bowler::STRING
        )::STRING AS BOWLER_REGISTRY_ID,
        GET(
            R.INFO:registry.people,
            D.VALUE:non_striker::STRING
        )::STRING AS NON_STRIKER_REGISTRY_ID,
        R.STG_FILE_NAME
    FROM CRICKET_DB.RAW.MATCH_LATEST_V R,
    LATERAL FLATTEN(
        INPUT => R.INNINGS
    ) I,
    LATERAL FLATTEN(
        INPUT => I.VALUE:overs
    ) O,
    LATERAL FLATTEN(
        INPUT => O.VALUE:deliveries
    ) D;
    CREATE OR REPLACE TRANSIENT TABLE
    CRICKET_DB.CLEAN.OFFICIAL_CLEAN_TBL
    COPY GRANTS AS
    SELECT
        R.MATCH_ID,
        O.KEY::STRING AS OFFICIAL_TYPE,
        N.VALUE::STRING AS OFFICIAL_NAME,
        GET(
            R.INFO:registry.people,
            N.VALUE::STRING
        )::STRING AS OFFICIAL_REGISTRY_ID,
        R.STG_FILE_NAME
    FROM CRICKET_DB.RAW.MATCH_LATEST_V R,
    LATERAL FLATTEN(
        INPUT => R.INFO:officials
    ) O,
    LATERAL FLATTEN(
        INPUT => O.VALUE
    ) N;
CREATE OR REPLACE VIEW
CRICKET_DB.CLEAN.WICKET_EVENT_V AS
SELECT
    D.MATCH_ID,
    D.INNINGS_NUMBER,
    D.OVER_NUMBER,
    D.DELIVERY_NUMBER,
    W.INDEX + 1 AS WICKET_EVENT_NUMBER,
    W.VALUE:player_out::STRING AS PLAYER_OUT,
    W.VALUE:kind::STRING AS DISMISSAL_TYPE,
    D.BOWLER,
    D.BOWLER_REGISTRY_ID,
    W.VALUE:fielders AS FIELDERS,
    CASE
        WHEN W.VALUE:kind::STRING IN
        (
            'bowled',
            'caught',
            'caught and bowled',
            'lbw',
            'stumped',
            'hit wicket'
        )
        THEN 1
        ELSE 0
    END AS BOWLER_CREDITED_WICKET
FROM CRICKET_DB.CLEAN.DELIVERY_CLEAN_TBL D,
LATERAL FLATTEN(
    INPUT => D.WICKET_DETAILS
) W;
    RETURN 'CLEAN layer refreshed successfully';
END;
$$;

CALL CRICKET_DB.CLEAN.SP_LOAD_CLEAN();
