import hashlib
import os
import json


def run_insert_statement(cur, value_dict, schema, table):
    """
    Inserts a record into a specified table within a schema using a temporary table.

    Parameters:
    cur (object): The database cursor or connection object used to execute SQL statements.
    value_dict (dict): A dictionary where keys are column names and values are the corresponding values to insert.
    schema (str): The schema where the target table is located.
    table (str): The name of the target table.

    The function performs the following steps:
    1. Extracts the column names and values from the provided dictionary.
    2. Constructs the SQL statements to:
       a. Create or replace a temporary table with the same structure as the target table.
       b. Insert the values into the temporary table.
       c. Insert the data from the temporary table into the target table.
    3. Executes the SQL statements sequentially.
    """

    # Extract values and column names from the dictionary
    values = list(value_dict.values())
    column_names = ', '.join(value_dict.keys())

    # Create placeholders for values
    value_placeholders = ', '.join([f':{i + 1}' for i in range(len(values))])

    # SQL statements for creating a temporary table, inserting into it, and final insertion
    temp_create = f"CREATE OR REPLACE TEMP TABLE TT LIKE {schema}.{table};"
    insert_to_temp = f"INSERT INTO TT ({column_names}) VALUES ({value_placeholders});"
    final_insert = f"INSERT INTO {schema}.{table} (SELECT * FROM TT);"

    # Execute the SQL statements
    try:
        cur.sql(temp_create).collect()
        cur.sql(insert_to_temp, values).collect()
        cur.sql(final_insert).collect()
    except:
        print(f'Error updating audit log for {schema}.{table}- Data not logged')


def update_report_details(cur, schema, table, update_statement, update_key, update_value):
    """
    Updates records in a specified table within a schema based on a given condition.

    Parameters:
    cur (object): The database cursor or connection object used to execute SQL statements.
    schema (str): The schema where the target table is located.
    table (str): The name of the target table.
    update_statement (str): The SQL update statement specifying the columns to update and their new values.
    update_key (str): The column name used as the key for the update condition.
    update_value (str): The value of the key column to identify the records to be updated.

    The function performs the following steps:
    1. Constructs the SQL update query with the provided update statement and condition.
    2. Executes the constructed SQL update query.
    """
    q = f'''
        update {schema}.{table}
            {update_statement}
        where {update_key} = '{update_value}'
    '''

    try:
        cur.sql(q).collect()
    except:
        print(f'could not access {schema}.{table} \n check to make sure it exists')


def log_report_details(deck_obj):
    """
    Logs the initial insert details at the REPORT level.

    Parameters:


    The function performs the following steps:
    1. Retrieves necessary schema and table names from environment variables.
    2. Constructs a dictionary with key details from the deck object and additional information.
    3. Calls the run_insert_statement function to insert the constructed dictionary into the specified table.
    """

    # Retrieve schema and table names from environment variables
    schema = os.getenv('audit_log_schema')
    table = os.getenv('audit_log_report_table')

    # Construct the dictionary with report details
    insert_dict = {'automation_id': deck_obj.automation_id,
                   'template_id': deck_obj.template_id,
                   'template_name': deck_obj.template_name,
                   'presentation_id': deck_obj.prs_id,
                   'presentation_name': deck_obj.title,
                   'presentation_url': deck_obj.deck_url,
                   'is_looker_SA_creds': os.path.basename(os.getenv('looker_creds')) == 'looker_service_acct.ini',
                   'update_hidden': deck_obj.update_hidden,
                   'is_test_run': os.getenv('is_test_run'),
                   'run_by': os.getenv('COMPUTERNAME', 'Unknown'),
                   'run_id':os.getenv('run_id')
                   }
    run_insert_statement(deck_obj.cur, insert_dict, schema, table)


def log_slide_details(slide_obj, is_added):
    """
        Logs the details of a slide at the SLIDE level.

        Parameters:
        slide_obj (object): An object containing details of the slide, such as IDs, numbers, and elements.
        is_added (bool): A flag indicating if the slide was added.

        The function performs the following steps:
        1. Retrieves the schema and table names from environment variables.
        2. Constructs a dictionary with key details from the slide object and additional information.
        3. Calls the run_insert_statement function to insert the constructed dictionary into the specified table.
        """

    # Retrieve schema and table names from environment variables
    schema = os.getenv('audit_log_schema')
    table = os.getenv('audit_log_slide_table')

    # Construct the dictionary with slide details
    insert_dict = {
        'automation_id': slide_obj.automation_id,
        'slide_id': slide_obj.slide_id,
        'slide_number': slide_obj.slide_number,
        'is_hidden': slide_obj.is_hidden,
        'is_added_slide': is_added,
        'elements_on_slide': len(slide_obj.slide_elements),
        'initial_speaker_notes': slide_obj.speaker_notes
    }

    # Call the function to insert the slide details into the specified table
    run_insert_statement(slide_obj.cur, insert_dict, schema, table)


def log_looker_api_details(slide_obj, update_note, update_dict, filter_dict, look_tuple):
    look, records, process_time = look_tuple
    schema = os.getenv('audit_log_schema')
    table = os.getenv('audit_log_looker_api_table')
    insert_dict = {'automation_id': slide_obj.automation_id,
                   'update_id': hashlib.md5((update_note + slide_obj.slide_id + slide_obj.automation_id).encode('utf-8')).hexdigest(),
                   'filters': json.dumps(filter_dict),
                   'look_id': look.id or update_dict.get('look_id'),
                   'update_type': update_dict.get('update_type'),
                   'sheet_id': update_dict.get('sheet_id'),
                   'sheet_name': update_dict.get('sheet_name'),
                   'cell': update_dict.get('cell'),
                   'looker_look_title': look.title or None,
                   'looker_model': str(look.model) or None,
                   'looker_view': look.query.view  or None,
                   'looker_last_updated': look.updated_at or None,
                   'looker_folder': look.folder.name or None,
                   'records': records or None,
                   'looker_share_url': look.query.share_url or None,
                   'api_process_time': process_time,
                   'look_id_filter_config': json.dumps(look.query.filter_config),
                   'look_id_viz_config': json.dumps(look.query.vis_config),
                   }
    run_insert_statement(slide_obj.cur, insert_dict, schema, table)


def log_google_api_details(slide_obj, update_note, save_image_time, replace_image_time, delete_image_time,
                           upload_csv_time):
    """
    Logs the details of Google API operations related to a slide.

    Parameters:
    slide_obj (object): An object containing details of the slide, such as IDs and elements.
    update_note (str): A note describing the update, used to generate a unique update ID.
    save_image_time (float): Time taken to save an image to Google Drive in seconds.
    replace_image_time (float): Time taken to replace an image in seconds.
    delete_image_time (float): Time taken to delete an image from Google Drive in seconds.
    upload_csv_time (float): Time taken to upload a CSV to Google Sheets in seconds.

    The function performs the following steps:
    1. Retrieves the schema and table names from environment variables.
    2. Constructs a dictionary with key details from the slide object and additional information.
    3. Calls the run_insert_statement function to insert the constructed dictionary into the specified table.
    """

    # Retrieve schema and table names from environment variables
    schema = os.getenv('audit_log_schema')
    table = os.getenv('audit_log_google_api_table')

    # Construct the dictionary with Google API operation details
    insert_dict = {
        'automation_id': slide_obj.automation_id,
        'update_id': hashlib.md5((update_note + slide_obj.slide_id + slide_obj.automation_id).encode('utf-8')).hexdigest(),
        'save_image_to_drive_seconds': save_image_time,
        'replace_image_seconds': replace_image_time,
        'delete_image_from_drive_seconds': delete_image_time,
        'upload_csv_to_sheets_seconds': upload_csv_time
    }

    # Call the function to insert the Google API details into the specified table
    run_insert_statement(slide_obj.cur, insert_dict, schema, table)


def log_query_run_details(slide_obj, update_note, update_dict, query_tuple):
    destination_table, records, process_time = query_tuple
    schema = os.getenv('audit_log_schema')
    table = os.getenv('audit_log_query_table')
    insert_dict = {'automation_id': slide_obj.automation_id,
                   'update_id': hashlib.md5((update_note + slide_obj.slide_id + slide_obj.automation_id).encode('utf-8')).hexdigest(),
                   'query_file_name': update_dict.get('file_name'),
                   'sheet_id': update_dict.get('sheet_id'),
                   'sheet_name': update_dict.get('sheet_name'),
                   'cell': update_dict.get('cell'),
                   'destination_table': destination_table,
                   'environment': update_dict.get('env') or 'non-phi',
                   'api_process_time': process_time
                   }
    run_insert_statement(slide_obj.cur, insert_dict, schema, table)


def log_instruction_details(slide_obj, update_note, update_dict, update_id, **kwargs):
    schema = os.getenv('audit_log_schema')
    table = os.getenv('audit_log_inst_table')
    insert_dict = {'automation_id': slide_obj.automation_id,
                   'update_id': update_id,
                   'slide_id': slide_obj.slide_id,
                   'update_instruction ': json.dumps(update_note),
                   'update_type': update_dict.get('update_type'),

                   }
    run_insert_statement(slide_obj.cur, insert_dict, schema, table)


def update_record_with_key_value_map(obj_class, id_field, id_value, schema, table, update_values):
    for key, value in update_values.items():
        if value is None:
            update_values[key] = 'NULL'

    update_statement = "SET " + ", ".join([f"{k} = {v}" for k, v in update_values.items()])

    q = f'''
            update {schema}.{table}
                {update_statement}
            where {id_field} = '{id_value}'
        '''

    try:
        obj_class.cur.sql(q).collect()
    except:
        print(f'could not access {schema}.{table} \n check to make sure it exists')
