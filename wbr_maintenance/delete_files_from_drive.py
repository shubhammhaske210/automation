import Python.automation_util.gdrive_utils as gu

if __name__ == '__main__':
    drive_conn, slide_conn, sheet_conn = gu.connect_to_all_google_apis()

    # folder_id = '1CSWpQYcAWLX8mF0CWikkt0cxl7r9LmmV'
    # query = f"'{folder_id}' in parents"
    # results = drive_conn.files().list(q=query, fields="files(id, name)").execute()

    query = "'root' in parents or 'me' in owners"
    results = drive_conn.files().list(q=query, fields="files(id, name)").execute()

    for r in results['files']:
        if r['name'] in (
                'temp_image.png', 'Grow Therapy MS by State data', 'Grow Therapy MS by State data','CBSA Gslide Test - SA',
                'Qualderm MS by State','Market Share TX Test - Grow Therapy data', 'template', 'copied_deck',
                'Grow Therapy SPO Recap data', 'Copied Replace Image Test', 'CBSA Gslide Test','CBSA Gslide Test - SA2',
                'Market Share TX Test - Grow Therapy','Market Share AZ Test - Grow Therapy data','python test - austin',
                'Market Share AZ Test - Grow Therapy', 'Grow Therapy - SPO','Grow Therapy - SPO data', 'skipped: CBSA Gslide Test - SA',
                'Qualderm SPO Recap', 'replacing image test', 'Grow Therapy SPO Recap', 'Qualderm MS by State data',
                'Qualderm SPO Recap data', 'Circle SPO Recap', 'Circle SPO Recap data', 'title','Test data','Test',
                'Grow Therapy MS by State', 'Grow Therapy MS by State data', 'Qualderm + Derm', 'Qualderm + Derm data'
        ):
            gu.delete_file_from_drive(drive_conn, r['id'])
        else:
            print(f"skipped: {r['name']} ")
