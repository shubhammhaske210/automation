import os
import Python.automation_util.gdrive_utils as gu


SOURCE_FILE = '1seAax_VAYHOOaMfTumyD8JSZ37lGMAEXBL73MYs8wC8'
# DESTINATION_FILE = '1SbI4SfsdUcxADuhqMzeEyg1rSI-kGetxNchkSI-aV3s'
DESTINATION_ID = '1bRnmHTpkLauLkXkhdVD55WRYkctee9n6'
if __name__ == '__main__':
    # os.environ['image_save_location'] = '1CSWpQYcAWLX8mF0CWikkt0cxl7r9LmmV'
    # os.environ['template_location'] = ''
    # os.environ['output_location'] = '1C1J4gbxC1_hz04y2kMDheP2qrE2lmZho'  # WBR Output (mydrive)
    # os.environ['looker_creds'] = os.path.join(os.path.dirname(__file__), 'credentials', SDK_CRED)

    drive_conn = gu.get_drive_connection()
    # gu.add_user_permissions_to_new_file(drive_conn,source_id=SOURCE_FILE, new_file_id=DESTINATION_FILE)

    # try:
    #     # Create the permission for the new file
    #     drive_conn.permissions().create(
    #         fileId=SOURCE_FILE,
    #         body=new_permission,
    #         fields='id',
    #         sendNotificationEmail=False,
    #         transferOwnership=False  # You can handle ownership separately if needed
    #     ).execute()
    #     # print(f"Permission {new_permission} applied to file {new_file_id}")
    # except Exception as e:
    #     print(f"Failed to apply permission {new_permission} to file {new_file_id}: {e}")

    gu.move_file_in_gdrive(drive_conn, SOURCE_FILE, DESTINATION_ID)