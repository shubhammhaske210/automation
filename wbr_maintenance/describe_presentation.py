import Python.automation_util.gdrive_utils as gu


from Python.WBR_Automation.wbr_utils import wbr_automation_utils as wau
import os
import looker_sdk


def get_element_type(element_dict):
    if 'shape' in element_dict.keys():
        return element_dict['shape']['shapeType']
    if 'table' in element_dict.keys():
        return 'table'

INI_PATH = r'C:\Users\connor.gerson\Documents\GitHub\client_reporting\Python\WBR_Automation'
if __name__ == '__main__':
    # Login to gdrive
    sdk = looker_sdk.init40(os.path.join(INI_PATH, "looker.ini"))
    drive_conn, slide_conn, sheet_conn = gl.connect_to_all_google_apis()
    # oauth_creds = gl.login_to_gslide_api()
    # gslides.initialize_credentials(oauth_creds)


    prs_id = '1dLkJnGTdIIs__9kHIkTykqEjvWQrxvNJnNdXhhA5_lQ'


    presentation = slide_conn.presentations().get(presentationId=prs_id).execute()
    slide_deet_master = []

    prs_summary = {'Total Slides': len(presentation['slides']),
                   'Hidden Slides': 0,
                   'Slides with No Update Notes': 0,
                   'Number of Updates': 0,
                   'Number of Look Updates': 0,
                   'Number of Manual Updates': 0,
                   'Number of gsheet Updates': 0,
                   'Look IDs': [],
                   'Model and Counts': {},
                   'View and Counts': {},
                   }

    for i, slide_dict in enumerate(presentation['slides']):
        print(i)
        slide_status = wau.initialize_slide_obj(slide_dict, prs_id, slide_conn, drive_conn, sheet_conn)
        slide_status.add_slide_number(i + 1)
        if slide_status.is_hidden:
            prs_summary['Hidden Slides'] += 1
            continue

        if slide_status.speaker_notes is None or len(slide_status.slide_update_notes_list) == 0:
            prs_summary['Slides with No Update Notes'] += 1

        if len(slide_status.slide_update_notes_list) > 0:
            prs_summary['Number of Updates'] += len(slide_status.slide_update_notes_list)

        for update_note in slide_status.slide_update_notes_list:
            update_dict = gu.get_update_map_from_notes(update_note)

            update_key = update_dict.get('update_type')
            if update_key == 'look':
                prs_summary['Number of Look Updates'] += 1
                look_id = str(update_dict['look_id'])
                try:
                    look = sdk.look(look_id=look_id)
                    model = look['query']['model']
                    if model in prs_summary['Model and Counts']:
                        prs_summary['Model and Counts'][model] += 1
                    else:
                        prs_summary['Model and Counts'][model] = 1

                    view = look['query']['view']
                    if view in prs_summary['View and Counts']:
                        prs_summary['View and Counts'][view] += 1
                    else:
                        prs_summary['View and Counts'][view] = 1
                except:
                    print(f'Could not access look {look_id}')
                prs_summary['Look IDs'].append(look_id)

            if update_key == 'manual':
                prs_summary['Number of Manual Updates'] += 1
            if update_key == 'gsheet':
                prs_summary['Number of gsheet Updates'] += 1
    print(prs_summary)
