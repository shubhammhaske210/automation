import re
import hashlib
from _datetime import datetime, timedelta
import time
import pytz
import looker_sdk
import os
import pandas as pd
import datetime as dt
import io

import Python.automation_util.looker_utils as lu
from Python.automation_util import cistern_conn, split_and_run_sql_file
from Python.WBR_Automation.wbr_utils.wbr_automation_class_config import SlideStatusTracker, DeckStatusTracker
from Python.WBR_Automation.audit_log import audit_log_utils as alu
from Python.slack.slack_core_module import slack_message as sm
import Python.automation_util.gdrive_utils as gu


def find_dict_by_key(dict_list, dict_key, obj_id):
    """
    Finds and returns a dictionary from a list where the 'obj_id' key matches the given obj_id.

    Args:
        dict_list (list): A list of dictionaries to search through.
        dict_key (str): the key to use
        obj_id (int): The object ID to search for.

    Returns:
        dict or None: The dictionary with the matching 'obj_id', or None if no match is found.
    """
    # Iterate over each dictionary in the list
    for dictionary in dict_list:
        # Check if the 'obj_id' key exists and matches the given obj_id
        if dictionary.get(dict_key) == obj_id:
            return dictionary
    # Return None if no matching dictionary is found
    return None


def get_height_and_width_from_note_or_element(slide_class, element_id, update_dict):
    """
    Retrieves the height and width of an element from a slide based on a note key.

    This function first attempts to obtain the height and width from the `note_key_` values.
    If the values are not available, it computes the height and width based on the element's
    dictionary, taking into account the element's size and transformation properties.

    Args:
        slide_class (SlideClass): An instance of the class representing the slide. This class
                                  must contain the attributes `update_metric_dict`, `slide_elements`,
                                  and `slide_update_keys`.
        note_key_ (str): The key used to retrieve the corresponding element ID and note values
                         from the `slide_class`.

    Returns:
        tuple: A tuple containing the height and width of the element in the form (height, width).

    Attributes:
        slide_class.update_metric_dict (dict): A dictionary mapping note keys to element IDs.
        slide_class.slide_elements (list): A list of dictionaries, each representing an element on the slide.
        slide_class.slide_update_keys (dict): A dictionary mapping note keys to dictionaries of note values,
                                              which may include 'height' and 'width'.

    Example:
        slide_class = SlideClass()  # An instance of the SlideClass with necessary attributes
        note_key_ = "example_key"
        height, width = get_height_and_width_from_note_or_element(slide_class, note_key_)
    """
    # Get the element ID from the note key
    # element_id = slide_class.update_metric_dict[note_key_]

    # Find the element dictionary using the element ID
    # element_dict = find_dict_by_key(slide_class.slide_elements, 'objectId', element_id)

    height = int(update_dict.get('height')) if update_dict.get('height') is not None else None
    width = int(update_dict.get('width')) if update_dict.get('width') is not None else None

    # below is legacy to pull the size of the object in google
    # Calculate height and width, defaulting to note values if available
    # Pop Pop!
    # height = height or int(
    #     element_dict['size']['height']['magnitude'] / 9525 * element_dict['transform']['scaleY'])
    # width = width or int(
    #     element_dict['size']['width']['magnitude'] / 9525 * element_dict['transform']['scaleX'])

    return height, width


def get_element_id_of_update_match(slide_status, note_key):
    """
    Retrieves the element ID of a slide element that matches a given note key pattern.

    This function iterates through the elements in the slide status and checks if any element's text
    contains a pattern matching the note key. If a match is found, the function returns the element's ID.
    If no match is found or an error occurs, the function returns None.

    Args:
        slide_status (SlideStatus): An instance of the SlideStatus class containing slide elements to be checked.
        note_key (str): The key used to search for a matching pattern within the text of slide elements.

    Returns:
        str or None: The ID of the matching element if found, otherwise None.

    Attributes:
        slide_status.slide_elements (list): A list of dictionaries, each representing an element on the slide.

    Example:
        slide_status = SlideStatus()  # An instance of the SlideStatus class with necessary attributes
        note_key = "example_key"
        element_id = get_element_id_of_update_match(slide_status, note_key)
    """
    pattern = r"\{\{([^{}]+)\}\}"
    text_reviewed = []

    try:
        for element in slide_status.slide_elements:
            element_text = gu.extract_element_text_v2(element)
            text_reviewed.append(element_text)  # Collect any text element

            if element_text is None:
                # No text found
                continue
            else:
                found_pattern = re.search(pattern, element_text)
                if found_pattern is not None and note_key in found_pattern.group(1):
                    return element['objectId']
                else:
                    continue
    except Exception as e:
        print(f'Error extracting text from element: {e}')
        print(f'Text extracted: {text_reviewed}')
        return None

    return None


def check_for_matching_slide_jinja_element(slide_status_, note_key_):
    """
    Checks if there is a matching slide element for a given note key and updates the slide status accordingly.

    This function attempts to find an element ID that matches the given note key within the slide status.
    If a match is found, it updates the slide status with the note key and element ID pair.
    The function returns a boolean indicating whether the match was successful.

    Args:
        slide_status_ (SlideStatus): An instance of the SlideStatus class representing the current slide status.
                                     This class must contain the method `add_update_key_element_id_pair`.
        note_key_ (str): The key used to retrieve the corresponding element ID within the slide status.

    Returns:
        bool: True if a matching element ID is found, False otherwise.

    Attributes:
        slide_status_.add_update_key_element_id_pair (method): A method that adds the note key and element ID pair
                                                               to the slide status.

    Example:
        slide_status_ = SlideStatus()  # An instance of the SlideStatus class with necessary attributes
        note_key_ = "example_key"
        success = check_for_matching_slide_jinja_element(slide_status_, note_key_)
    """
    # Get the element ID that matches the note key
    element_id = get_element_id_of_update_match(slide_status_, note_key_)

    return element_id


def convert_list_to_notes_text(data_list):
    """
       Converts a list of dictionaries into a formatted string with each dictionary on a new line.

       This function takes a list of dictionaries and converts each dictionary into a string
       where key-value pairs are separated by a colon and a space. Each dictionary is placed
       on a new line, and key-value pairs within a dictionary are separated by commas.

       Args:
           data_list (list): A list of dictionaries to be converted into a formatted string.

       Returns:
           str: A formatted string representation of the list of dictionaries
    """
    lines = []
    for item in data_list:
        line = ', '.join(f"{key}: {value}" for key, value in item.items())
        lines.append(line)
    return '\n'.join(lines)


def add_update_note_to_slide(slide_status_):
    """
       Adds an update note to the slide's speaker notes.

       This function appends a summary of updates to the existing speaker notes of a slide.
       The update summary is formatted from the metrics contained in the slide status.

       Args:
           slide_status_ (SlideStatus): An instance of the SlideStatus class containing information
                                        about the slide, including current speaker notes and metrics.

       Returns:
           None
       """

    # Convert the time to EST
    timestamp = dt.datetime.now(pytz.timezone('US/Eastern')).strftime('%m-%d-%Y %H:%M:%S %Z')

    # Create the update notes string by combining existing speaker notes and the update summary
    notes_update_string = (slide_status_.speaker_notes +
                           '\n' +
                           '***' +
                           '\n' +
                           'Slide Update Summary: ' + timestamp +
                           '\n' +
                           convert_list_to_notes_text(slide_status_.get_all_metrics()) +
                           '\n' +
                           '***'
                           )

    # Update the slide notes using the provided connection and IDs
    gu.update_slide_notes(slide_conn=slide_status_.slide_conn,
                          presentation_id=slide_status_.prs_id,
                          notes_id=slide_status_.speaker_notes_id,
                          notes_text=notes_update_string)


def add_update_status_to_slide_note_class(slide_class, note_key_, status, note='', timestamp=0, is_manual_update=False):
    """
    Adds an update status metric to a slide metrics tracking class. The status indicates whether
    the update was successful or a failure, and it captures the time elapsed since a given start time.

    Args:
        slide_class (SlideStatusTracker): The instance of the slide metrics tracking class.
        note_key_ (str): The key identifying the specific element or section of the slide being updated.
        status (bool): The status of the update, indicating success or failure.
        note (str, optional): Additional notes about the update. Defaults to an empty string.
        timestamp (float, optional): The start time (timestamp) when the update process began. Defaults to 0.
        is_manual_update (bool, optional): Flag if this is a manual update

    """
    element_update_status = {
        'Key': note_key_,
        'Success': status,
        'Notes': note,
        'Time': int(timestamp)
    }

    # Add the metric to the slide metrics class
    slide_class.add_metric_status(status, element_update_status, is_manual_update)


def get_count_of_slides_in_deck(slide_conn, prs_id):
    """
    Gets the number of slides in a deck with a slide connection and a presentation ID
    """
    presentation = slide_conn.presentations().get(presentationId=prs_id).execute()
    slides = presentation.get('slides', [])
    return len(slides)


def get_deck_update_notes(deck_obj):
    """
    Pulls together the full note string of the deck updates
    """
    successful_slide_list = deck_obj.get_list_of_slides_with_attribute('Success')
    successful_slide_numbers = [slide[0] for slide in successful_slide_list]
    notes_sum = (
        'Update Summary:\n'
        f'Successfully updated slides {len(successful_slide_numbers)} - {successful_slide_numbers}\n'
        f'Total Time: {int(deck_obj.total_time)}s'
    )

    # Check if manual Google Sheets update is required and append the note
    if deck_obj.requires_manual_gsheet_update:
        notes_sum += '\nNOTE - A manual Refresh of Gsheets required. Tools > Linked Objects > Update All'

    # Create manual update and error summaries only if they are not empty
    manual_summary = deck_obj.get_metric_summary('Manual')
    manual_summary_ = f'Manual Updates Required:\n{manual_summary}' if manual_summary else ''

    error_summary = deck_obj.get_metric_summary('Error')
    error_summary_ = f'Error Summary:\n{error_summary}' if error_summary else ''

    automation_id_ = f'Automation ID : {deck_obj.automation_id}'

    # Combine all summaries into one string
    note_str = '\n\n'.join(filter(None, [automation_id_, notes_sum, manual_summary_, error_summary_]))
    return note_str


def add_summary_stat_slide(deck_obj):
    """
    Adds a summary statistics slide to a Google Slides presentation.

    Parameters:
    slide_conn: The connection object to the Google Slides API.
    deck_obj: An object representing the deck, containing various statistics and metrics.
    """
    prs_id = deck_obj.prs_id

    # Get the current number of slides to determine the insertion index
    insertion_index = get_count_of_slides_in_deck(deck_obj.slide_conn, prs_id)

    try:
        new_slide_id = gu.insert_slide_from_template(deck_obj.slide_conn,
                                                     prs_id,
                                                     slide_template_name='TITLE',
                                                     insertion_index=insertion_index)
    except Exception as e:
        # adds a blank template if error
        new_slide_id = gu.insert_slide_from_template(deck_obj.slide_conn, prs_id)

    if new_slide_id is not None:
        # clear elements on slide
        delete_all_elements_on_slide(deck_obj.slide_conn, prs_id, new_slide_id)

        note_str = get_deck_update_notes(deck_obj)

        # add our deck notes
        gu.add_box_with_text_to_slide(deck_obj.slide_conn, prs_id, new_slide_id, note_str)
    else:
        print('Unable to add summary slide')


def delete_all_elements_on_slide(slide_conn, prs_id, slide_id):
    """
    Gets the elements on a single slide, and then deletes each element on the slide
    """
    elements = slide_conn.presentations().pages().get(presentationId=prs_id, pageObjectId=slide_id).execute()[
        'pageElements']
    # for e in elements:
    gu.delete_elements_on_slide(slide_conn=slide_conn, prs_id=prs_id, element_id_list=[e['objectId'] for e in elements])


def flag_for_manual_update(slide_status, update_dict):
    # The function flags a slide for manual update by adding a specific note and status to the slide's note class.

    # Calls a method to add update status to the slide note class
    add_update_status_to_slide_note_class(slide_status,
                                          note_key_=update_dict.get('update_key'),
                                          status=False,
                                          note=f"Manual update required for update_key {update_dict.get('update_key')}",
                                          timestamp=time.time() - slide_status.slide_start_time,
                                          is_manual_update=True)


def _get_look(sdk, look_id, slide_obj, update_dict):
    try:
        return sdk.look(look_id=look_id)
    except Exception as e:
        note = f'Look details failed to pull from SDK - check permissions or confirm valid look: {look_id}'
        _add_update_status(slide_obj, update_dict.get('update_key'), False, note)
        return None


def _get_data_from_look_id(sdk, look, format_, update_dict, filter_dict, slide_obj, **kwargs):
    """
        Retrieves data from Looker based on the provided look ID and format.

        Args:
            sdk: The Looker SDK instance.
            look: The Looker Look object.
            format_: The format of the data to retrieve (e.g., 'csv', 'png').
            update_dict: Dictionary with update details including 'update_key'.
            filter_dict: Dictionary with filters to apply when querying Looker.
            slide_obj: The slide object containing slide-related information.
            **kwargs: Additional arguments to pass to the Looker query functions.

        Returns:
            The data retrieved from Looker if successful, otherwise None.
        """
    if filter_dict:
        try:
            return lu.run_inline_query(sdk, look, format_, update_dict, filter_dict, **kwargs)
        except Exception as e:
            # Update status to indicate failure in running inline query
            _add_update_status(slide_obj, update_dict['update_key'], False, 'Fail - Error running inline query')
            return None
    else:
        # Get the data using the normal SDK method
        return lu.get_look_with_sdk(sdk, format_, look, update_dict, **kwargs)


def update_gsheet_data_in_slide(sdk, slide_obj, update_note, update_dict, filter_dict):
    """
    Updates Google Sheet data in a slide using Looker data.

    Args:
        sdk: The Looker SDK instance.
        slide_obj: The slide object containing slide-related information.
        update_dict: Dictionary with update details including 'look_id' and 'update_key'.
        filter_dict: Dictionary with filters to apply when querying Looker.
    """

    look_id = update_dict.get('look_id')
    t0 = time.time()

    look = _get_look(sdk, look_id, slide_obj, update_dict)
    try:
        csv_data = _get_data_from_look_id(sdk, look, 'csv', update_dict, filter_dict, slide_obj)

    except Exception as e:
        add_update_status_to_slide_note_class(slide_obj,
                                              note_key_=update_dict.get('update_key'),
                                              status=False,
                                              note=f'Fail - Could not download CSV from Looker API - look ID {look_id}',
                                              timestamp=time.time() - slide_obj.slide_start_time)
        return

    t1 = time.time()
    look_process_time = t1 - t0

    try:
        # Save the CSV data to Google Sheets
        is_successful = gu.save_csv_to_gsheet_gspread(pd.read_csv(io.StringIO(csv_data)), slide_obj, update_dict)
    except Exception as e:
        is_successful = False
    t2 = time.time()
    upload_csv_time = t2 - t1

    # Add update status to slide note class
    add_update_status_to_slide_note_class(slide_obj,
                                          note_key_=update_dict.get('update_key'),
                                          status=is_successful,
                                          note=f'Fail - Could not add csv data to sheet - look ID {look_id}' if not is_successful else {
                                              look_id},
                                          timestamp=time.time() - slide_obj.slide_start_time)

    # Flag the slide object for Google Sheet refresh
    slide_obj.flag_for_gsheet_refresh()

    if os.getenv('log_updates', 'True') == 'True':
        alu.log_google_api_details(slide_obj, update_note, None, None, None, upload_csv_time)

    # returns look class, None for number of records, process Looker time
    return look, len(csv_data), look_process_time


def add_look_to_slide(sdk, slide_obj, update_note, update_dict, filter_dict):
    """
       Adds a Looker visualization to a slide based on the update dictionary provided.
       #todo this is fairly straightforward, but can likely be cleaned up a bit more

       Args:
           sdk: Looker SDK instance to fetch the look.
           slide_obj: The current slide status object of the slide.
           update_note: the string containing the full update instruction
           update_dict: Dictionary containing update details like update_key and look_id.
           filter_dict: Dictionary containing any additional filters to apply

       Returns:
           None
       """
    note_key = update_dict['update_key'].lower()
    element_id = check_for_matching_slide_jinja_element(slide_obj, note_key)

    if not element_id:
        _add_update_status(slide_obj, note_key, False, 'Could not find matching Jinja Key on Slide')
        return

    look_id = update_dict.get('look_id')

    if len(look_id) < 1:
        add_update_status_to_slide_note_class(slide_obj,
                                              note_key_=note_key,
                                              status=False,
                                              note='No Look ID provided',
                                              timestamp=time.time() - slide_obj.slide_start_time)
        return None, None, None

    t0 = time.time()
    look = _get_look(sdk, look_id, slide_obj, update_dict)
    if not look:
        return

    if os.getenv('is_mbr', 'false').lower() == 'true':
        # check for existence of MBR filter in the filter expression - skips if not found
        if not (any(f in filter_dict.keys() for f in (look.query.filters or [])) \
                or any(f in list(filter_dict.keys()) for f in (look.query.filter_expression or ''))):
            add_update_status_to_slide_note_class(slide_obj,
                                                  note_key_=note_key,
                                                  status=False,
                                                  note='Monthly Filter does not exist in look',
                                                  timestamp=time.time() - slide_obj.slide_start_time)
            return

    image_io = _get_image_io(sdk, look, slide_obj, update_dict, filter_dict)
    t1 = time.time()
    look_process_time = t1 - t0

    if not image_io:
        return

    png_google_id = _upload_image_to_drive(image_io, slide_obj, note_key)
    if not png_google_id:
        return
    t2 = time.time()
    save_image_time = t2 - t1

    is_successful = gu.replace_image_in_slide_with_key(slide_conn=slide_obj.slide_conn,
                                                       presentation_id=slide_obj.prs_id,
                                                       slide_id=slide_obj.slide_id,
                                                       image_id=png_google_id,
                                                       update_key=note_key)
    t3 = time.time()
    replace_image_time = t3 - t2

    # Delete image after upload
    gu.delete_file_from_drive(slide_obj.drive_conn, png_google_id)
    t4 = time.time()
    delete_image_time = t4 - t3

    notes = f"share_url - {look.query['share_url']}, look_url - https://zocdoc.cloud.looker.com/looks/{update_dict['look_id']}"
    add_update_status_to_slide_note_class(slide_obj,
                                          note_key_=note_key,
                                          status=is_successful,
                                          note='Fail - Could not add PNG to slide' if not is_successful else notes,
                                          timestamp=time.time() - slide_obj.slide_start_time)

    if os.getenv('log_updates', 'True') == 'True':
        alu.log_google_api_details(slide_obj, update_note, save_image_time, replace_image_time, delete_image_time, None)

    # returns look class, None for number of records, process Looker time
    return look, None, look_process_time


def _add_update_status(slide_obj, note_key, status, note):
    add_update_status_to_slide_note_class(slide_obj,
                                          note_key_=note_key,
                                          status=status,
                                          note=note,
                                          timestamp=time.time() - slide_obj.slide_start_time)


def _get_image_io(sdk, look, slide_obj, update_dict, filter_dict):
    """
    Retrieve an image in the form of a BytesIO object based on the provided parameters.

        Args:
            sdk: The Looker SDK instance.
            look: The Looker Look object.
            slide_obj: The slide object where the status will be updated.
            update_dict: A dictionary containing update details including height and width.
            filter_dict: A dictionary containing filter details for the inline query.

        Returns:
            A BytesIO object containing the image if successful, otherwise None.
    """

    try:
        image_byte_string = _get_data_from_look_id(sdk, look, 'png', update_dict, filter_dict, slide_obj)

        # Convert the byte string to a BytesIO object
        image_io = io.BytesIO(image_byte_string)

        # Check if the BytesIO object is empty
        if image_io.getbuffer().nbytes == 0:
            # Update status to indicate failure in loading the image
            _add_update_status(slide_obj, update_dict.get('update_key'), False, 'Fail - Image failed to load')
        return image_io

    except Exception as e:
        # Update status to indicate a potential timeout issue
        msg = image_byte_string if 'Error' in image_byte_string else 'Fail - Potential timeout or access Issue'
        _add_update_status(slide_obj, update_dict.get('update_key'), False, msg)
        return None


def _upload_image_to_drive(image_io, slide_obj, note_key):
    """
     Upload an image from a BytesIO object to Google Drive.

     Args:
         image_io: A BytesIO object containing the image to upload.
         slide_obj: The slide object that contains the drive connection.
         note_key: The key used to update the status note.

     Returns:
         The result of the upload if successful, otherwise None.
     """
    try:
        # Upload the image to Google Drive using the provided connection and folder ID from environment variables
        return gu.upload_image_to_drive(slide_obj.drive_conn, image_io, folder_id=os.environ.get('image_save_location'))
    except Exception as e:
        # Update status to indicate failure in uploading the image
        _add_update_status(slide_obj, note_key, False, 'Fail - Could not upload PNG to gdrive')
        return None


def add_date_to_slide(slide_status, update_dict):
    """
        Adds the current date to the slide at the specified update key.

        Args:
            slide_status: The current status object of the slide.
            update_dict: The dictionary containing update instructions

        Returns:
            None
        """
    date_style = '%m/%d/%Y'
    offset = int(update_dict.get('day_offset') or 0)

    formatted_date = (datetime.now() + timedelta(days=offset)).strftime(date_style)
    update_key = update_dict.get('update_key')
    update_key_ = '{{' + update_key + '}}'
    is_successful = False
    note = f'Fail - Could not replace text {update_key}'

    try:
        r = gu.replace_text_in_slide(slide_obj=slide_status, new_text=formatted_date, update_key=update_key_)
        if len(r['replies'][0]['replaceAllText']) > 0:
            is_successful = True
            note = None
    except Exception as e:
        pass

    add_update_status_to_slide_note_class(slide_status,
                                          note_key_=update_dict.get('update_key'),
                                          status=is_successful,
                                          note=note,
                                          timestamp=time.time() - slide_status.slide_start_time)


def run_custom_sql(slide_obj, update_dict, update_note):
    """
        Runs a custom SQL file if it exists and processes the results.

        Parameters:
        slide_obj (object): An object representing the slide.
        update_dict (dict): A dictionary containing update details, including the SQL file name.
        """
    github_repo = 'https://github.com/Zocdoc/client_reporting/blob/main/Python/WBR_Automation'
    # Construct the file path for the SQL file
    file_name = f"{update_dict.get('file_name')}.sql"
    file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sql_queries', file_name)
    github_link = f'{github_repo}/sql_queries/{file_name}'

    cur = slide_obj.cur
    if update_dict.get('env') == 'deid':
        cur = slide_obj.cur_deid

    # Check if the SQL file exists
    if not os.path.exists(file_path):
        # Log failure status if the file does not exist
        add_update_status_to_slide_note_class(slide_obj,
                                              note_key_=update_dict.get('file_name'),
                                              status=False,
                                              note=f'Fail - Could not find {file_name} in repo',
                                              timestamp=time.time() - slide_obj.slide_start_time)
        print(f"Can't file file: {file_path}")
        return

    # Establish a session and run the SQL file
    t0 = time.time()
    query_results = split_and_run_sql_file.split_and_run(cur, file_path)
    destination_table = split_and_run_sql_file.grab_destination_table_from_file(file_path)
    query_run_time = time.time() - t0

    query_df = []
    upload_csv_time = None
    if query_results:
        try:
            # Convert query results to a DataFrame
            query_df = pd.DataFrame(query_results)

            # Save DF to Google Sheets
            t1 = time.time()

            if update_dict.get('cell') is not None and update_dict.get('sheet_name') is not None:
                gu.save_csv_to_gsheet_gspread(query_df, slide_obj, update_dict)
            upload_csv_time = time.time() - t1
        except:
            # we can get here if there is no output from the query
            pass

        if os.getenv('log_updates', 'True') == 'True':
            alu.log_google_api_details(slide_obj, update_note, None, None, None, upload_csv_time)

        is_successful = True

        sheet_link = f"https://docs.google.com/spreadsheets/d/{update_dict.get('sheet_id')}/"

        note = f'Query data saved to {destination_table} \nsheet link: {sheet_link} \ngithub link: {github_link}\n'

    elif update_dict.get('cell') is None:
        # this implies no query output expected, which is ok - still clear the range
        if update_dict.get('clear_range') is not None:
            gu.clear_gsheet_range_from_update_dict(update_dict)
        is_successful = True
        note = f"No output from query expected"
    else:
        if update_dict.get('clear_range') is not None:
            gu.clear_gsheet_range_from_update_dict(update_dict)

        # this should be updated, because no output doesnt mean fail
        is_successful = False
        note = f'Fail - No output from Query - check delimiter or query logic: {github_link}'

    add_update_status_to_slide_note_class(slide_obj,
                                          note_key_=file_name,
                                          status=is_successful,
                                          note=note,
                                          timestamp=time.time() - slide_obj.slide_start_time)

    # returns look class, None for number of records, process  time
    return destination_table, len(query_df), query_run_time


def run_update_pathway_from_update_dict(sdk, slide_obj, update_note, update_dict, filter_dict):
    # This is now when we do our actions based on the update type
    key_update_type = update_dict.get('update_type')
    is_successful = False
    try:
        if key_update_type == 'look' or (
                key_update_type == 'look_mbr'
                and os.getenv('is_mbr', 'False').lower() == 'true') or (
                key_update_type == 'look_wbr'
                and not os.getenv('is_mbr', 'False').lower() == 'true'):
            look_tuple = add_look_to_slide(sdk, slide_obj, update_note, update_dict, filter_dict)
            if os.getenv('log_updates', 'True') == 'True' and look_tuple is not None:
                try:
                    alu.log_looker_api_details(slide_obj, update_note, update_dict, filter_dict, look_tuple)
                except:
                    print(f"Could not update Instruction from Look update_key:{update_dict.get('update_key')}")
                is_successful = any(x and len(str(x)) > 0 for x in look_tuple[0:1])  # True if there's a look attached


        elif key_update_type == 'gsheet' or (
                key_update_type == 'gsheet_mbr' and os.getenv('is_mbr', 'False').lower() == 'true'):
            csv_tuple = update_gsheet_data_in_slide(sdk, slide_obj, update_note, update_dict, filter_dict)
            if os.getenv('log_updates', 'True') == 'True' and csv_tuple is not None:
                try:
                    alu.log_looker_api_details(slide_obj, update_note, update_dict, filter_dict, csv_tuple)
                except:
                    print(f"Could not update Instruction from gsheet look_id: {update_dict.get('look_id')}")
                is_successful = any(x and len(str(x)) > 0 for x in csv_tuple[0:1])  # True if there's a look attached

        elif (key_update_type == 'query' and not slide_obj.skip_wbr_query) or (
                key_update_type == 'query_mbr' and os.getenv('is_mbr', 'False').lower() == 'true'):
            query_tuple = run_custom_sql(slide_obj, update_dict, update_note)
            if os.getenv('log_updates', 'True') == 'True' and query_tuple is not None:
                try:
                    alu.log_query_run_details(slide_obj, update_note, update_dict, query_tuple)
                except:
                    print(f"Could not update query log: file_name= {update_dict.get('file_name')}")
            # True if there's a destination table or results - this should handle deid queries
            is_successful = any(x and len(str(x)) > 0 for x in query_tuple[0:1])




        elif key_update_type == 'date':
            add_date_to_slide(slide_obj, update_dict)
            is_successful = True

        elif key_update_type in ('update_hidden', 'skip_wbr_query'):  # these are special slide level master arguments
            is_successful = True
        elif key_update_type == 'manual':
            flag_for_manual_update(slide_obj, update_dict)
            is_successful = True
        else:
            # should include WBR/MBR updates that arent triggering
            is_successful = None

        return is_successful
    except Exception as e:
        print(
            f"Error in update pathway: {str(e)}\nUpdate type: {update_dict.get('update_type')}\nUpdate note: {update_note}")
        return False


def initialize_slide_obj(slide_dict, deck_obj):
    """
    Sets up the slide object with initial info
    """
    slide_obj = SlideStatusTracker()

    slide_obj.fill_slide_details(slide_dict, deck_obj)
    slide_obj.add_slide_conn(deck_obj.slide_conn)
    slide_obj.add_drive_conn(deck_obj.drive_conn)
    slide_obj.add_sheet_conn(deck_obj.sheet_conn)
    slide_obj.add_snowflake_cursor(deck_obj.cur)
    slide_obj.add_snowflake_deid_cursor(deck_obj.cur_deid)

    return slide_obj


def core_wbr_automation(deck_obj):
    """
    This is the primary workflow for updating WBRs
    Args:
        deck_obj: The deck object, containing API connections and presentation details

    Returns:

    """
    # Loop through each slide in the presentation
    for i, slide_dict in enumerate(deck_obj.presentation['slides']):
        slide_number = i + 1

        # Will process select slides if slides_in_scope not None
        if deck_obj.slides_in_scope is not None and slide_number not in deck_obj.slides_in_scope:
            continue
        # Initialize the slide object

        slide_obj = initialize_slide_obj(
            slide_dict,
            deck_obj
        )
        slide_obj.add_slide_number(slide_number)

        if os.getenv('log_updates', 'True') == 'True':
            alu.log_slide_details(slide_obj, False)

        if slide_obj.is_hidden:
            if not deck_obj.update_hidden and not slide_obj.update_hidden:
                deck_obj.update_deck_stats_from_slide_class(slide_obj)
                continue

        # Skip slides with no notes or without update instructions
        if not slide_obj.speaker_notes or not slide_obj.slide_update_notes_list:
            deck_obj.update_deck_stats_from_slide_class(slide_obj)
            continue

        print(
            f'slide {slide_obj.slide_number} - {len(slide_obj.slide_update_notes_list)} Updates dict: {slide_obj.slide_update_notes_list}')

        for update_note in slide_obj.slide_update_notes_list:
            try:
                update_dict, filter_dict = gu.get_update_map_from_notes(update_note)
                missing_update_keys = slide_obj.validate_update_map_input_keys(update_dict)
            except Exception as e:
                print(f'error in validating keys, moving to next instruction: {str(e)}')
                print(f'{update_note}')
                continue

            inst_update_id = hashlib.md5(
                (update_note + slide_obj.slide_id + deck_obj.automation_id).encode('utf-8')).hexdigest()
            if os.getenv('log_updates', 'True') == 'True':
                alu.log_instruction_details(slide_obj, update_note, update_dict, inst_update_id)

            # If there are missing keys, update the fail note and move to the next update
            if missing_update_keys:
                add_update_status_to_slide_note_class(
                    slide_obj,
                    note_key_=update_note,
                    status=False,
                    note=missing_update_keys,
                    timestamp=time.time() - slide_obj.slide_start_time)
                continue

            slide_obj.add_slide_update_instructions(update_dict)

            is_successful = False
            for attempt in range(2):
                try:
                    # Execute the update pathway
                    is_successful = run_update_pathway_from_update_dict(deck_obj.sdk, slide_obj, update_note,
                                                                        update_dict,
                                                                        filter_dict)
                    break
                except Exception as e:
                    if 'HttpError 500' in str(e) and attempt == 0:  # retry if 500 error
                        msg = f'500 Error when slide {i + 1} in {deck_obj.title}. \n<@connor.gerson> Attempting to reprocess'
                        sm.send_slack_message(os.environ.get('alert_channel_hook'), msg)
                        time.sleep(15)
                        deck_obj.refresh_connections()
                        slide_obj.refresh_connections(deck_obj)
                        continue
                    else:
                        break

            # update the audit log
            if os.getenv('log_updates', 'True') == 'True':
                updates = {'end_time_utc': 'getdate()',
                           'is_successful': is_successful}
                alu.update_record_with_key_value_map(slide_obj,
                                                     id_field='update_id',
                                                     id_value=inst_update_id,
                                                     schema=os.getenv('audit_log_schema'),
                                                     table=os.getenv('audit_log_inst_table'),
                                                     update_values=updates)

        # Add update note to slide and update deck stats
        t0 = time.time()
        add_update_note_to_slide(slide_obj)
        add_notes_section_time = time.time() - t0

        deck_obj.update_deck_stats_from_slide_class(slide_obj)

        # update slide log
        if os.getenv('log_updates', 'True') == 'True':
            updates = {'add_slide_summary_notes_seconds ': add_notes_section_time}
            alu.update_record_with_key_value_map(deck_obj, id_field='automation_id',
                                                 id_value=deck_obj.automation_id,
                                                 schema=os.getenv('audit_log_schema'),
                                                 table=os.getenv('audit_log_slide_table'), update_values=updates)

    # Add summary statistics slide
    add_summary_stat_slide(deck_obj)
    print(deck_obj.deck_url)


def initialize_deck(template_dict):
    """
    Initializes the deck object.

    Args:
        template_dict: Template details

    Returns:
        deck_obj: Initialized deck object
    """
    return DeckStatusTracker(
        template_dict,
        drive_conn=gu.get_drive_connection(),
        slide_conn=gu.get_slide_connection(),
        sheet_conn=gu.get_sheet_connection(),
        looker_sdk=looker_sdk.init40(os.environ.get('looker_creds')),
        cur=cistern_conn.snowflake_conn(use_sso=True),
        cur_deid=cistern_conn.snowflake_conn_deid(use_sso=True),
        create_copy=template_dict.get('create_copy', True)
    )


def handle_permissions(deck_obj):
    """
    Handle permission transfers when creating a copy.

    Args:
        deck_obj: The deck object

    """
    if deck_obj.create_copy:
        gu.add_user_permissions_to_new_file(deck_obj.drive_conn, deck_obj.template_id, deck_obj.prs_id)


def log_initial_report(deck_obj):
    """
    Log the initial report details.

    Args:
        deck_obj: The deck object

    """
    if os.getenv('log_updates', 'True') == 'True':
        alu.log_report_details(deck_obj)


def process_core_wbr(deck_obj):
    """
    Process the core WBR automation and handle errors.

    Args:
        deck_obj: The deck object

    """
    try:
        core_wbr_automation(deck_obj)
        deck_obj.deck_completed = True
    except Exception as e:
        print(e)
        add_summary_stat_slide(deck_obj)
        msg = f"Error in running core module - attempting to add slide summary details"
        print(msg)
        send_error_message_from_core_module(deck_obj, msg)


def clear_temp_images(deck_obj):
    """
    Clear all temporary images.

    Args:
        deck_obj: The deck object
    """
    try:
        gu.clear_all_existing_temp_images(deck_obj.drive_conn, os.environ.get('image_save_location'))
    except Exception as e:
        print(e)


def record_run_status(deck_obj):
    """
    Record the run status in the tracker.

    Args:
        deck_obj: The deck object
    """
    if not os.getenv('is_test_run', 'False') == 'True':
        try:
            deck_obj.record_status(deck_obj.deck_completed)
        except TypeError:
            print('Could not record in the GSheet tracker')


def log_final_report(deck_obj):
    """
    Log the final report with the update.

    Args:
        deck_obj: The deck object
    """
    if os.getenv('log_updates', 'True') == 'True':
        updates = {'report_end_time_utc': 'getdate()', 'is_successful': True}
        alu.update_record_with_key_value_map(deck_obj, id_field='automation_id', id_value=deck_obj.automation_id,
                                             schema=os.getenv('audit_log_schema'),
                                             table=os.getenv('audit_log_report_table'), update_values=updates)


def send_slack_alert(deck_obj):
    """
    Send a Slack alert if there are any messages.

    Args:
        deck_obj: The deck object
    """
    if len(deck_obj.slack_message) > 0:
        msg = deck_obj.generate_deck_details()
        msg = (f'Attn: {deck_obj.slack_message} \n\n'
               f'Full Deck Processed: `{deck_obj.deck_completed}`\n\n\n'
               f'*Summary*: \n'
               f'{msg}')
        sm.send_slack_message(deck_obj.slack_hook, msg)


def handle_script_failure(template_dict, deck_obj, error):
    """
    Handle script failures and send alert to Slack.

    Args:
        template_dict: Template details
        deck_obj: The deck object
        error: The error encountered
    """
    try:
        msg = (f'Could not complete deck updates\n'
               f'Error Details: `{str(error)}`\n\n\n'
               f'*Summary*:'
               )
        msg += deck_obj.generate_deck_details() + '\n\n'
        msg = f'{deck_obj.slack_message} \n\n{msg}\n\n'

    except Exception as e2:
        msg = (f"Error initializing deck object \n\n"
               f"Error Details: `{str(error)}`"
               f"\n\n&"
               f"\n\n"
               f"`{str(e2)}`"
               f"\n\n"
               f"template_id: `{template_dict.get('template_id')}`\n\n")

    msg += f"<@shubham.mhaske> & <@connor.gerson> (cc: {template_dict.get('slack_alert')})"
    sm.send_slack_message(os.environ.get('alert_channel_hook'), msg)


def send_error_message_from_core_module(deck_obj, msg):
    """
    Send an error message to Slack.

    Args:
        deck_obj: The deck object
        msg: The error message
    """
    full_msg = f"{deck_obj.slack_alert}\n\n{deck_obj.deck_url}\n\n{msg}"
    sm.send_slack_message(deck_obj.slack_hook, full_msg)


def move_wbr_file(deck_obj):
    """
    Moves the completed file to the specified directory.
    :param deck_obj:
    :return:
    """
    if deck_obj.deck_completed and len(deck_obj.destination_folder_id) > 1:
        try:
            gu.move_file_in_gdrive(deck_obj.drive_conn, deck_obj.prs_id, deck_obj.destination_folder_id)
            deck_obj.deck_move_successful = True
        except Exception as e:
            print(f'Could not move deck Error:\n{e}')


def reprocess_timeout_errors(deck_obj, reprocess_list):
    """
    Reprocesses timeout errors by extracting update and filter data from the notes
    and applying the looker SDK update to each corresponding slide object.

    Args:
        sdk: The Deck object
        reprocess_list (list): The list of details for timeout errors
                            Each timeout error contains information about the slide object and the update notes.

    This function iterates over each timeout error in the deck object, attempts to process the update and filter data
    from the notes, and applies the update to the slide using the Looker SDK. If an error occurs during processing,
    it prints an error message.
    """
    for timeout_error_list in reprocess_list:
        for u in timeout_error_list:
            try:
                update_dict, filter_dict = gu.get_update_map_from_notes(u.get('update_note')[0])
                is_successful = add_look_to_slide(deck_obj.sdk,
                                                  slide_obj=u.get('slide_obj'),
                                                  update_note=u.get('update_note')[0],
                                                  update_dict=update_dict,
                                                  filter_dict=filter_dict)
                if is_successful is not None:
                    # print(f'Reprocessed successfully {update_dict}')
                    deck_obj.decrement_errors(u.get('slide_obj'))
                else:
                    print(f'Could not reprorcess {update_dict}')
            except Exception as e:
                print(f"Could not reprocess timeout errors Error:\n{e}\n Note: {u.get('update_note')[0]}")
        add_update_note_to_slide(timeout_error_list[0].get('slide_obj'))


def run_main_wbr_script(template_dict):
    """
    Initializes the deck object, and general update handling.

    Args:
        template_dict: the dictionary containing the template details

    """
    deck_obj = None
    for attempt in range(2):
        try:
            deck_obj = initialize_deck(template_dict)

            # transfers permissions to copy
            handle_permissions(deck_obj)

            # logs report in audit log tables
            log_initial_report(deck_obj)

            # all updates here
            process_core_wbr(deck_obj)

            # attempt to reprocess timeouts
            if len(deck_obj.reprocess_details) > 0:
                reprocess_timeout_errors(deck_obj, deck_obj.reprocess_details)

            # safety check to clear images
            clear_temp_images(deck_obj)

            # updates gsheet tracker
            record_run_status(deck_obj)

            # update audit log
            log_final_report(deck_obj)

            # move file
            move_wbr_file(deck_obj)

            # send slack messages
            send_slack_alert(deck_obj)

            # exit loop if complete
            break

        except Exception as e:
            if 'HttpError 500' in str(e) and attempt == 0:
                # retry if 500 error
                msg = f'500 Error when processing deck {deck_obj.title}. \n<@connor.gerson> Attempting to reprocess'
                sm.send_slack_message(os.environ.get('alert_channel_hook'), msg)
                time.sleep(15)
                continue
            else:
                handle_script_failure(template_dict, deck_obj, e)
                break
