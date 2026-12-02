
import streamlit as st
import sqlite3
import pandas as pd
import mysql.connector


st.set_page_config(
    page_title="Alcohol Consumption Records",
    page_icon="",
    layout="wide"
)


# ---------------- DATABASE CONNECTION ----------------

def get_connection(database, mysql_config):
    if database == "SQLite":
        return sqlite3.connect("alcohol.db")

    return mysql.connector.connect(**mysql_config)


def get_placeholder(database):
    if database == "SQLite":
        return "?"
    return "%s"


# ---------------- CREATE TABLE ----------------

def create_table(database, mysql_config):
    conn = None
    cursor = None

    try:
        conn = get_connection(database, mysql_config)
        cursor = conn.cursor()

        if database == "SQLite":
            query = """
                CREATE TABLE IF NOT EXISTS alcohol_records (
                    participant_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    weekday_consumption INTEGER NOT NULL,
                    weekend_consumption INTEGER NOT NULL
                )
            """
        else:
            query = """
                CREATE TABLE IF NOT EXISTS alcohol_records (
                    participant_id VARCHAR(30) PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    age INT NOT NULL,
                    weekday_consumption INT NOT NULL,
                    weekend_consumption INT NOT NULL
                )
            """

        cursor.execute(query)
        conn.commit()

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# ---------------- INSERT RECORD ----------------

def insert_record(database, mysql_config, record):
    conn = None
    cursor = None

    try:
        conn = get_connection(database, mysql_config)
        cursor = conn.cursor()

        placeholder = get_placeholder(database)

        query = f"""
            INSERT INTO alcohol_records
            (participant_id, name, age,
             weekday_consumption, weekend_consumption)
            VALUES ({placeholder}, {placeholder},
                    {placeholder}, {placeholder}, {placeholder})
        """

        cursor.execute(query, record)
        conn.commit()

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# ---------------- READ RECORDS ----------------

def fetch_records(database, mysql_config, query=None, params=()):
    conn = None
    cursor = None

    try:
        conn = get_connection(database, mysql_config)
        cursor = conn.cursor()

        if query is None:
            query = """
                SELECT participant_id, name, age,
                       weekday_consumption, weekend_consumption
                FROM alcohol_records
            """

        cursor.execute(query, params)
        records = cursor.fetchall()

        return records

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# ---------------- UPDATE RECORD ----------------

def update_record(database, mysql_config, record):
    conn = None
    cursor = None

    try:
        conn = get_connection(database, mysql_config)
        cursor = conn.cursor()

        placeholder = get_placeholder(database)

        query = f"""
            UPDATE alcohol_records
            SET name = {placeholder},
                age = {placeholder},
                weekday_consumption = {placeholder},
                weekend_consumption = {placeholder}
            WHERE participant_id = {placeholder}
        """

        cursor.execute(query, record)
        conn.commit()

        return cursor.rowcount

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# ---------------- DELETE RECORD ----------------

def delete_record(database, mysql_config, participant_id):
    conn = None
    cursor = None

    try:
        conn = get_connection(database, mysql_config)
        cursor = conn.cursor()

        placeholder = get_placeholder(database)

        query = f"""
            DELETE FROM alcohol_records
            WHERE participant_id = {placeholder}
        """

        cursor.execute(query, (participant_id,))
        conn.commit()

        return cursor.rowcount

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# ---------------- VALIDATION ----------------

def validate_record(name, age, weekday, weekend):
    if not name.strip():
        return "Name cannot be empty."

    if age < 1 or age > 120:
        return "Age must be between 1 and 120."

    if weekday < 0 or weekday > 10:
        return "Weekday consumption must be between 0 and 10."

    if weekend < 0 or weekend > 10:
        return "Weekend consumption must be between 0 and 10."

    return None


# ---------------- APPLICATION ----------------

st.title("Alcohol Consumption Record Management")
st.write("Manage participant records using SQLite or MySQL.")

st.sidebar.header("Database Settings")

database = st.sidebar.selectbox(
    "Select Database",
    ["SQLite", "MySQL"]
)

mysql_config = {
    "host": st.sidebar.text_input(
        "MySQL Host",
        value="localhost"
    ),
    "user": st.sidebar.text_input(
        "MySQL Username",
        value="root"
    ),
    "password": st.sidebar.text_input(
        "MySQL Password",
        type="password"
    ),
    "database": st.sidebar.text_input(
        "MySQL Database",
        value="alcohol_db"
    )
}

try:
    create_table(database, mysql_config)
    st.sidebar.success("Database connected")

except Exception as e:
    st.sidebar.error("Database connection failed")
    st.error(str(e))
    st.stop()


page = st.sidebar.radio(
    "Navigation",
    ["Create", "Read", "Update", "Delete"]
)


# ---------------- CREATE PAGE ----------------

if page == "Create":
    st.header("Create New Record")

    with st.form("create_form"):
        participant_id = st.text_input("Participant ID")
        name = st.text_input("Name")
        age = st.number_input(
            "Age",
            min_value=1,
            max_value=120,
            value=18
        )

        weekday = st.number_input(
            "Weekday Consumption",
            min_value=0,
            max_value=10,
            value=0
        )

        weekend = st.number_input(
            "Weekend Consumption",
            min_value=0,
            max_value=10,
            value=0
        )

        submitted = st.form_submit_button("Insert Record")

    if submitted:
        error = validate_record(name, age, weekday, weekend)

        if not participant_id.strip():
            st.error("Participant ID cannot be empty.")

        elif error:
            st.error(error)

        else:
            try:
                record = (
                    participant_id.strip(),
                    name.strip(),
                    int(age),
                    int(weekday),
                    int(weekend)
                )

                insert_record(database, mysql_config, record)
                st.success("Record inserted successfully.")

            except Exception as e:
                st.error(f"Error inserting record: {e}")


# ---------------- READ PAGE ----------------

elif page == "Read":
    st.header("View and Search Records")

    age_min = st.number_input(
        "Minimum Age",
        min_value=1,
        max_value=120,
        value=1
    )

    age_max = st.number_input(
        "Maximum Age",
        min_value=1,
        max_value=120,
        value=120
    )

    search_text = st.text_input(
        "Search by Participant ID or Name"
    )

    consumption_type = st.selectbox(
        "Consumption Filter",
        ["None", "Weekday", "Weekend"]
    )

    consumption_min = st.number_input(
        "Minimum Consumption",
        min_value=0,
        max_value=10,
        value=0
    )

    placeholder = get_placeholder(database)

    query = """
        SELECT participant_id, name, age,
               weekday_consumption, weekend_consumption
        FROM alcohol_records
        WHERE age >= {0} AND age <= {0}
    """.format(placeholder)

    params = [int(age_min), int(age_max)]

    if search_text.strip():
        query += f"""
            AND (participant_id LIKE {placeholder}
                 OR name LIKE {placeholder})
        """

        search_value = "%" + search_text.strip() + "%"
        params.extend([search_value, search_value])

    if consumption_type == "Weekday":
        query += f"""
            AND weekday_consumption >= {placeholder}
        """
        params.append(int(consumption_min))

    elif consumption_type == "Weekend":
        query += f"""
            AND weekend_consumption >= {placeholder}
        """
        params.append(int(consumption_min))

    try:
        records = fetch_records(
            database,
            mysql_config,
            query,
            tuple(params)
        )

        columns = [
            "Participant ID",
            "Name",
            "Age",
            "Weekday Consumption",
            "Weekend Consumption"
        ]

        if records:
            df = pd.DataFrame(records, columns=columns)
            st.dataframe(df, use_container_width=True)
            st.write("Total records:", len(records))
        else:
            st.info("No records found.")

    except Exception as e:
        st.error(f"Error retrieving records: {e}")


# ---------------- UPDATE PAGE ----------------

elif page == "Update":
    st.header("Update Existing Record")

    try:
        records = fetch_records(database, mysql_config)

        if not records:
            st.info("No records available to update.")

        else:
            participant_ids = [
                record[0] for record in records
            ]

            selected_id = st.selectbox(
                "Select Participant ID",
                participant_ids
            )

            selected_record = next(
                record for record in records
                if record[0] == selected_id
            )

            with st.form("update_form"):
                name = st.text_input(
                    "Name",
                    value=selected_record[1]
                )

                age = st.number_input(
                    "Age",
                    min_value=1,
                    max_value=120,
                    value=int(selected_record[2])
                )

                weekday = st.number_input(
                    "Weekday Consumption",
                    min_value=0,
                    max_value=10,
                    value=int(selected_record[3])
                )

                weekend = st.number_input(
                    "Weekend Consumption",
                    min_value=0,
                    max_value=10,
                    value=int(selected_record[4])
                )

                submitted = st.form_submit_button(
                    "Update Record"
                )

            if submitted:
                error = validate_record(
                    name, age, weekday, weekend
                )

                if error:
                    st.error(error)

                else:
                    record = (
                        name.strip(),
                        int(age),
                        int(weekday),
                        int(weekend),
                        selected_id
                    )

                    updated = update_record(
                        database,
                        mysql_config,
                        record
                    )

                    if updated:
                        st.success("Record updated successfully.")
                    else:
                        st.warning("No record was updated.")

    except Exception as e:
        st.error(f"Error updating record: {e}")


# ---------------- DELETE PAGE ----------------

elif page == "Delete":
    st.header("Delete Existing Record")

    try:
        records = fetch_records(database, mysql_config)

        if not records:
            st.info("No records available to delete.")

        else:
            participant_ids = [
                record[0] for record in records
            ]

            selected_id = st.selectbox(
                "Select Participant ID",
                participant_ids
            )

            selected_record = next(
                record for record in records
                if record[0] == selected_id
            )

            st.write("Selected record:")
            st.write(selected_record)

            with st.form("delete_form"):
                confirmation = st.checkbox(
                    "I confirm that I want to delete this record."
                )

                submitted = st.form_submit_button(
                    "Delete Record"
                )

            if submitted:
                if confirmation:
                    deleted = delete_record(
                        database,
                        mysql_config,
                        selected_id
                    )

                    if deleted:
                        st.success("Record deleted successfully.")
                    else:
                        st.warning("No record was deleted.")

                else:
                    st.warning(
                        "Please confirm before deleting."
                    )

    except Exception as e:
        st.error(f"Error deleting record: {e}")
