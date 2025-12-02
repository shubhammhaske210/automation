import time
import unittest
import Python.automation_util.gdrive_utils as gu
from _datetime import datetime
import hashlib
import os
import looker_sdk
from Python.automation_util import cistern_conn

GSHEET_ID = '1szFvsCchOhQUs7Z2ROK5558_PPOkDthUZFlMl7Ik6Wg'
SHEET_NAME = 'WBR Output Tracker v2'

# This is the map of minimum required keys for updates
SLIDE_KEY_MAP = {'look': {'look_id', 'update_type', 'update_key'},
                 'look_wbr': {'look_id', 'update_type', 'update_key'},
                 'look_mbr': {'look_id', 'update_type', 'update_key'},
                 'gsheet': {'look_id', 'update_type', 'sheet_id', 'sheet_name', 'cell'},
                 'gsheet_mbr': {'look_id', 'update_type', 'sheet_id', 'sheet_name', 'cell'},
                 # 'query': {'file_name', 'update_type', 'sheet_id', 'sheet_name', 'cell'},
                 'query': {'file_name', 'update_type'},
                 'query_mbr': {'file_name', 'update_type'},
                 'date': {'update_type', 'update_key'},
                 'manual': {'update_type'},
                 'slack_alert': {'msg'},
                 'update_hidden': {'value'},
                 'skip_wbr_query': {'value'},
                 }


class DeckStatusTracker:
    def __init__(self,
                 template_dict,
                 drive_conn,
                 slide_conn,
                 sheet_conn,
                 cur,
                 cur_deid,
                 looker_sdk=None,
                 create_copy=True):
        """
        Initializes a new instance of DeckStatusTracker. This class stores a high-level summary
        of a presentation deck's status, including tracking successful slides, their error counts,
        and providing functionality to increment error counts as they occur.

        Args:
            template_dict (dict): The dict of the template details.
            drive_conn (object): Connection object to Google Drive API.
            slide_conn (object): Connection object to Google Slides API.
            sheet_conn (object): Connection object to Google Sheets API.
            cur: Snowflake connection
            looker_sdk (object, optional): SDK for Looker API. Defaults to None.
            destination_folder_id (str, optional): Folder ID where the copied presentation will be saved. Defaults to None.
            create_copy (bool, optional): Flag to create a copy of the template. Defaults to True.
        """
        self.slides = {}
        self.deck_url = ""
        self.prs_id = ""

        self.total_time = 0
        self.requires_manual_gsheet_update = False
        self.template_id = template_dict.get('template_id')
        self.drive_conn = drive_conn
        self.slide_conn = slide_conn
        self.sheet_conn = sheet_conn
        self.cur = cur
        self.cur_deid = cur_deid
        self.sdk = looker_sdk
        self.create_copy = create_copy
        self.title = 'Unnamed WBR Template Output'
        self.presentation = None
        self.automation_id = None
        self.run_id = None
        self.template_name = None
        self.destination_folder_id = template_dict.get('destination_folder_id')
        self.deck_move_successful = False
        self.slack_message = template_dict.get('slack_alert') or ''
        self.update_hidden = template_dict.get('update_hidden') or False
        self.slides_in_scope = template_dict.get('slides_in_scope') or None
        self.slack_hook = template_dict.get('slack_hook') or os.environ.get('alert_channel_hook')
        self.deck_completed = False
        self.reprocess_details = []

        # create/access the presentation
        self.initialize_deck()

    def initialize_deck(self):
        template = self.slide_conn.presentations().get(presentationId=self.template_id).execute()
        self.template_name = template['title']

        # Determine the template type (MBR/WBR) based on 'is_mbr'
        template_type = 'MBR' if os.getenv('is_mbr', 'False').lower() == 'true' else 'WBR'

        if self.create_copy:
            self.title = template['title'].replace('API Template', template_type) + ' - ' + \
                         str(datetime.today()).split(' ')[0]

            prs_obj = gu.copy_file_in_drive(drive_connection=self.drive_conn,
                                            file_id=self.template_id,
                                            # new_location_id=os.environ.get('output_location'),
                                            new_file_name=f"{self.title}"
                                            )
            self.prs_id = prs_obj['id']
        else:
            self.title = template['title']
            self.prs_id = self.template_id

        # Retrieve the created or existing presentation
        self.presentation = self.slide_conn.presentations().get(presentationId=self.prs_id).execute()
        self.deck_url = f'https://docs.google.com/presentation/d/{self.prs_id}'

        hash_id = self.prs_id + str(datetime.now().timestamp())
        self.automation_id = hashlib.md5(hash_id.encode('utf-8')).hexdigest()
        run_id = os.environ.get('run_id') or '0'
        self.run_id = hashlib.md5(run_id.encode('utf-8')).hexdigest()

        print(f'{self.title} - {self.deck_url}')
        print(f'Automation ID - {self.automation_id}')

    def generate_hash_id(self):
        hash_id = self.prs_id + str(datetime.now().timestamp())
        self.automation_id = hashlib.md5(hash_id.encode('utf-8')).hexdigest()

    def add_to_slack_message(self, string):
        self.slack_message += string

    def refresh_connections(self):
        self.drive_conn=gu.get_drive_connection(),
        self.slide_conn=gu.get_slide_connection(),
        self.sheet_conn=gu.get_sheet_connection(),
        self.sdk=looker_sdk.init40(os.environ.get('looker_creds')),
        self.cur=cistern_conn.snowflake_conn(use_sso=False),
        self.cur_deid=cistern_conn.snowflake_conn_deid(use_sso=False),

    def increment_count_on_slide(self, slide_number, type_, count=1):
        """
        Increments the manual count for a given slide.

        Args:
            slide_number (int): The number of the slide for which to increment the count.
            type_ (str): The key in the slide's dictionary to increment.
            count (int): The number of counts to increment (default is 1).
        """

        if slide_number in self.slides:
            # If the slide exists, check if the count_key is present
            if type_ in self.slides[slide_number]:
                self.slides[slide_number][type_] += count
            else:
                # If the count_key is not present, initialize it
                self.slides[slide_number][type_] = count
        else:
            # If the slide does not exist, create it and initialize the count_key
            self.slides[slide_number] = {type_: count}

    def update_deck_stats_from_slide_class(self, slide_obj):
        """
        Updates deck statistics based on a slide's metrics.

        Args:
            slide_obj (SlideStatusTracker): The slide object containing update metrics.

        """
        self.total_time += time.time() - slide_obj.slide_start_time

        if getattr(slide_obj, 'is_hidden', False):
            self.increment_count_on_slide(slide_obj.slide_number, 'Hidden', 1)

        if hasattr(slide_obj, 'speaker_notes_id') and not slide_obj.speaker_notes_id:
            self.increment_count_on_slide(slide_obj.slide_number, 'No Speaker Notes', 1)

        # Record Errors
        if len(slide_obj.fail_metrics) > 0:
            self.increment_count_on_slide(slide_obj.slide_number, 'Error', len(slide_obj.fail_metrics))
            # flag_timeout_errors - updated to accept both old and new timeout response
            timeout_keywords = ['read timeout', 'signal timed out']
            reprocess_dict_list = [{'slide_obj': slide_obj,
                                    'update_note': [k for k in slide_obj.slide_update_notes_list if f.get('Key') in k],
                                    } for f in slide_obj.fail_metrics
                                   if any(keyword in f.get('Notes', '').lower() for keyword in timeout_keywords)]
            if len(reprocess_dict_list) > 0:
                self.reprocess_details.append(reprocess_dict_list)

        # Record Success
        if len(slide_obj.fail_metrics) == 0 and len(slide_obj.manual_metrics) == 0 and len(
                slide_obj.slide_update_notes_list) > 0:
            self.increment_count_on_slide(slide_obj.slide_number, 'Success', 1)
            for u in slide_obj.slide_update_instructions:
                self.increment_count_on_slide(slide_obj.slide_number, u['update_type'], 1)
                # self.increment_success_count_on_slide(u['update_type'])

        # Record Manual
        if len(slide_obj.manual_metrics) > 0:
            self.increment_count_on_slide(slide_obj.slide_number, 'Manual', len(slide_obj.manual_metrics))

        self.requires_manual_gsheet_update = (slide_obj.requires_manual_gsheet_refresh or
                                              self.requires_manual_gsheet_update)

        if len(slide_obj.slack_message) > 0:
            self.add_to_slack_message(slide_obj.slack_message)

    def decrement_errors(self,slide_obj):
        """
        Decreases the error count, and increases success count on a slide.
        """
        self.increment_count_on_slide(slide_obj.slide_number, 'Error', -1)
        self.increment_count_on_slide(slide_obj.slide_number, 'Success', 1)
        if self.slides[slide_obj.slide_number]['Error'] == 0:
            del self.slides[slide_obj.slide_number]['Error']

    def get_list_of_slides_with_attribute(self, att):
        """
        Gets a list of slides that have a specific attribute.

        Args:
            att (str): The attribute to filter slides by.

        Returns:
            list: A list of tuples containing slide numbers and the value of the specified attribute.
        """
        return [(s, self.slides[s][att]) for s in self.slides if att in self.slides[s] and self.slides[s][att]]

    def get_metric_summary(self, metric):
        """
        Counts the slides with no a provided metric. Possible metrics 'errors' 'manual'

        #todo right now this is where control for slide number for a 0 insertion index
        Returns:
            int: The details of the errors
        """
        error_descriptions = [
            f'Slide Num: {slide_num}, {metric} count: {slide_details[metric]}'
            for slide_num, slide_details in self.slides.items()
            if metric in slide_details and slide_details[metric] > 0
        ]
        return '\n'.join(error_descriptions)

    def record_status(self, status):
        sheet_id = GSHEET_ID
        sheet_name = SHEET_NAME
        save_col = 'a'
        msg_body = [self.title,
                    str(datetime.today()).split(' ')[0],
                    self.deck_url,
                    'Complete' if status else 'Fail',
                    str(int(self.total_time)),
                    str(len(self.slides)),
                    str(len(self.get_list_of_slides_with_attribute('Success'))),
                    str(len(self.get_list_of_slides_with_attribute('Manual'))),
                    str(len(self.get_list_of_slides_with_attribute('Error'))),
                    str(sum([a[1] for a in self.get_list_of_slides_with_attribute('look')])),
                    str(sum([a[1] for a in self.get_list_of_slides_with_attribute('gsheet')])),
                    ]
        body = {
            'values': [msg_body]
        }

        empty_cell = gu.find_first_empty_cell_in_sheet_column(self.sheet_conn, sheet_id, sheet_name, save_col)
        range_name = sheet_name + '!' + f'{save_col}{empty_cell}'
        gu.save_data_to_gsheet(self.sheet_conn, sheet_id, range_name, body)

    def generate_deck_details(self):
        paths = ['look', 'gsheet', 'query']
        success_total = sum([a[1] for attr in paths for a in self.get_list_of_slides_with_attribute(attr)])
        summary = {'Deck Name': f'`{self.title}`',
                   'Process Time': '`' + str(int(self.total_time)) + 's' + '`',
                   'Location': f'`https://drive.google.com/drive/folders/{self.destination_folder_id}`' if self.deck_move_successful else '`Could not move to destination folder`',
                   'Deck URL': f'`{self.deck_url}`',
                   'Automation ID': f'`{self.automation_id}`',
                   'Total Slides': len(self.slides),
                   'Successful Updates': success_total,
                   'Errors': sum([a[1] for a in self.get_list_of_slides_with_attribute('Error')]),
                   'Manual Tags': sum([a[1] for a in self.get_list_of_slides_with_attribute('Manual')]),
                   'Look updates': sum([a[1] for a in self.get_list_of_slides_with_attribute('look')]),
                   'gsheet updates': sum([a[1] for a in self.get_list_of_slides_with_attribute('gsheet')]),
                   'Queries': sum([a[1] for a in self.get_list_of_slides_with_attribute('query')]),

                   }
        formatted_string = '\n'.join([f'{key}: {value}' for key, value in summary.items() if value != 0])
        return formatted_string


class SlideStatusTracker:
    # these are the minimum keys required to perform a given action on a slide

    def __init__(self):
        """
        Initializes a new instance of SlideStatusTracker, which stores slide details and success and failure metrics
        for updates made to slides.
        """
        self.slide_id = None
        self.speaker_notes = ""
        self.prs_id = str()
        self.speaker_notes_id = []
        self.success_metrics = []
        self.manual_metrics = []
        self.fail_metrics = []
        self.update_metric_dict = {}
        self.slide_elements = []
        self.is_hidden = False
        self.slide_update_notes_list = []
        self.slide_number = int()
        self.slide_update_instructions = list()
        self.slide_start_time = time.time()
        self.requires_manual_gsheet_refresh = False
        self.drive_conn = None
        self.sheet_conn = None
        self.slide_conn = None
        self.cur = None
        self.cur_deid = None
        self.automation_id = None
        self.slack_message = ''
        self.update_hidden = False
        self.skip_wbr_query = False

    def set_slide_id(self, slide_id):
        """
        Sets the slide ID for the tracker. Resets metrics and notes if a new slide ID is set.

        Args:
            slide_id (int or str): The identifier for the slide.
        """
        if self.slide_id != slide_id:
            self.slide_id = slide_id
            self.speaker_notes = ""
            self.success_metrics = []
            self.fail_metrics = []
            self.update_metric_dict = {}
            self.slide_elements = []

    def add_to_slack_message(self, string):
        self.slack_message += string

    def add_speaker_notes(self, notes):
        """
                Adds or updates speaker notes.

                Args:
                    notes (str): Speaker notes associated with the slide.
                """
        self.speaker_notes = notes

    def flag_for_gsheet_refresh(self):
        """
                Updates the flag that will indicate if the deck requires a manual gsheet refresh

                """
        self.requires_manual_gsheet_refresh = True

    def add_slide_conn(self, slide_conn):
        self.slide_conn = slide_conn

    def add_drive_conn(self, drive_conn):
        self.drive_conn = drive_conn

    def add_sheet_conn(self, sheet_conn):
        self.sheet_conn = sheet_conn

    def add_snowflake_cursor(self, cur):
        self.cur = cur

    def add_snowflake_deid_cursor(self, cur_deid):
        self.cur_deid = cur_deid

    def validate_update_map_input_keys(self, update_dict):
        # this function checks to make sure all relevant update key are available
        # this can fail if passed an invalid key

        actual_keys = [a.lower() for a in list(update_dict.keys())]

        update_type = update_dict.get('update_type')
        keys_required = SLIDE_KEY_MAP.get(update_type)
        if update_type is None:
            return f'Fail - Missing Key: **update_type**'
        elif keys_required is None:
            return f'Fail - No update path found for update_type= **{update_type}**'
        else:
            # Calculate missing keys
            return set(keys_required) - set(actual_keys)


    def refresh_connections(self, deck_obj):
        self.add_sheet_conn(deck_obj.sheet_conn)
        self.add_slide_conn(deck_obj.slide_conn)
        self.add_drive_conn(deck_obj.drive_conn)
        self.add_snowflake_cursor(deck_obj.cur)
        self.add_snowflake_deid_cursor(deck_obj.cur_deid)


    def add_presentation_id(self, prs_id_):
        """
                Adds or updates the presentation id.

                Args:
                    prs_id_ (str): the presentation_id of the deck
                """
        self.prs_id = prs_id_

    def add_slide_update_instructions(self, update_dict_):
        """
                Adds the update instructions to the object

                Args:
                    update_dict_ (dict): Instructions within the Speaker notes associated with the slide.
                """
        self.slide_update_instructions.append(update_dict_)

    def add_slide_number(self, num):
        """
                adds the slide number

                Args:
                    num (int): the number of the slide
                """
        self.slide_number = num

    def refresh_slide_details(self):
        # todo this may end up just increasing our API calls too much
        pass

    def fill_slide_details(self, slide_dict_, deck_obj):
        """
        Fetches and populates the speaker notes and slide elements for the slide based on the current slide ID.
        Requires the slide ID to be set beforehand.

        Args:
            slide_dict_ (dict): dictionary containing details of the slide.
            deck_obj : the deck object slide class
        """
        self.slide_id = slide_dict_['objectId']
        self.add_presentation_id(deck_obj.prs_id)
        self.automation_id = deck_obj.automation_id
        if self.slide_id is not None:
            try:
                self.is_hidden = gu.is_slide_hidden(slide_dict_)
                self.speaker_notes = gu.get_notes_string(slide_dict_)
                if self.speaker_notes is not None:
                    self.speaker_notes_id = gu.get_notes_object_id_from_slide_dict(slide_dict_)
                    self.slide_update_notes_list = gu.split_speaker_notes_by_jinja_pattern(self.speaker_notes)

                self.update_hidden = any(
                    'value:true' in a.replace(' ', '').lower() for a in self.slide_update_notes_list if
                    'update_type:update_hidden' in a.replace(' ', '').lower())
                self.skip_wbr_query = any(
                    'value:true' in a.replace(' ', '').lower() for a in self.slide_update_notes_list if
                    'update_type:skip_wbr_query' in a.replace(' ', '').lower()) and os.environ.get('is_mbr') == 'True'
                self.slide_elements = slide_dict_.get('pageElements', [])
            except Exception as e:
                raise Exception(f"An error occurred while fetching slide details: {e}")
        else:
            raise ValueError("Slide ID must be populated before fetching details.")

    def add_slide_elements(self, slide_elements):
        """
                Adds or updates speaker notes.
                #todo should this automatically happen if the slide id is added/

                Args:
                    slide_elements (list): a list of dictionary's containing all slide elements
                """
        self.all_slide_elements = slide_elements

    def add_metric_status(self, is_success, metric_dict, is_manual):
        """
        Adds a dictionary containing metrics for a slide update, classified as a success or failure.

        Args:
            is_success (bool): Boolean identifier indicating if the update was successful.
            metric_dict (dict): A dictionary with keys and values representing specific metrics,
                                such as the number of attempts, successes, failures, and any
                                other relevant data.
        """
        if not isinstance(metric_dict, dict):
            raise ValueError("Metrics must be provided as a dictionary.")
        if not isinstance(is_success, bool):
            raise ValueError("is_success must be boolean.")

        if is_success and not is_manual:
            self.success_metrics.append(metric_dict)
        elif is_manual:
            self.manual_metrics.append(metric_dict)
        else:
            self.fail_metrics.append(metric_dict)

    def get_all_success_metrics(self):
        """
        Returns a list of all metric dictionaries that have been added as successes.

        Returns:
            list of dict: A list containing all the successful metric dictionaries.
        """
        return self.success_metrics

    def get_all_fail_metrics(self):
        """
        Returns a list of all metric dictionaries that have been added as failures.

        Returns:
            list of dict: A list containing all the failure metric dictionaries.
        """
        return self.fail_metrics

    def get_all_metrics(self):
        """
        Returns a list of all metric dictionaries, both successes and failures.

        Returns:
            list of dict: A list containing all the metric dictionaries.
        """
        return self.success_metrics + self.manual_metrics + self.fail_metrics

    def __str__(self):
        """
        Provides a string representation of all stored metrics, combining both successes and failures.

        Returns:
            str: A formatted string displaying all metrics, separated by new lines.
        """
        all_metrics = self.get_all_metrics()
        return '\n'.join(f"{metric}" for metric in all_metrics)


class TestGsheetDictionaryKeys(unittest.TestCase):
    def test_required_keys_present(self):
        # The dictionary you want to test
        test_dict = {
            'look_id': 101,
            'sheet_id': 202,
            'cell': 'A1'
            # 'sheet_name' is intentionally missing to demonstrate the test failure
        }

        # Set of required keys
        required_keys = {'look_id', 'sheet_id', 'sheet_name', 'cell'}

        # Get the keys from the dictionary
        actual_keys = set(test_dict.keys())

        # Calculate missing keys
        missing_keys = required_keys - actual_keys

        # Check if there are any missing keys
        self.assertTrue(len(missing_keys) == 0, f"Missing keys: {missing_keys}")
