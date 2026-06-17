import json
from datetime import datetime
import requests

webhook_url = 'https://chat.googleapis.com/v1/spaces/AAQAmqPLRLo/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=psUf6rqYqJvckh2I8YU6dWQf-q0gi2D9knHHUr9opAI'

def build_email_text(bot_check_list):
    widths = {
        "Endpoint": 14,
        "Developer": 16,
        "Deployed": 8,
        "Status": 6,
        "Message": 10,
        "Results": 7
    }

    header = "{:<{Endpoint}} | {:<{Developer}} | {:^{Deployed}} | {:^{Status}} | {:^{Message}} | {:^{Results}}".format(
        "Endpoint", "Developer", "Deployed", "Status", "Message", "Results", **widths
    )

    separator = "-" * len(header)

    rows = []
    for info in bot_check_list:
        row = "{:<{Endpoint}} | {:<{Developer}} | {:^{Deployed}} | {:^{Status}} | {:^{Message}} | {:^{Results}}".format(
            info['endpoint_name'],
            info['Developer'],
            info['Deployed'],
            info['Status'],
            info['Message'],
            info['Results'],
            **widths
        )
        rows.append(row)

    final_text = "\n".join([header, separator] + rows)

    return f"""
    <b>XB:3619 | Quick Commerce India API Status</b><br><br>
    <b>Overall Status:</b> Working<br>
    <b>Checked At:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br><br>
    <pre>{final_text}</pre>
    """

def build_message(all_checks_data):
    overall_status = "🟢 Working"
    table_rows = []

    # Column widths (adjust as needed)
    widths = {
        "Endpoint": 14,
        "Developer": 16,
        "Deployed": 8,
        "Status": 6,
        "Message": 10,
        "Results": 7
    }

    for info in all_checks_data:
        endpoint = info.get("endpoint_name", "")[:widths["Endpoint"]]
        developer = info.get("Developer", "")[:widths["Developer"]]
        deployed = info.get("Deployed", "")[:widths["Deployed"]]
        status = str(info.get("Status", ""))[:widths["Status"]]
        message = info.get("Message", "")[:widths["Message"]]
        results = info.get("Results", "")[:widths["Results"]]

        if message == "Not Working":
            overall_status = "🔴 Not Working"

        # Format each row with fixed width and right padding
        row = "{:<{Endpoint}} | {:<{Developer}} | {:^{Deployed}} | {:^{Status}} | {:^{Message}} | {:^{Results}}".format(
            endpoint, developer, deployed, status, message, results, **widths
        )
        table_rows.append(row)

    # Header
    header = "{:<{Endpoint}} | {:<{Developer}} | {:^{Deployed}} | {:^{Status}} | {:^{Message}} | {:^{Results}}".format(
        "Endpoint", "Developer", "Deployed", "Status", "Message", "Results", **widths
    )

    separator = "-" * len(header)

    # Build final message
    lines = [
        "📊 *XB:3619 | Quick Commerce India API Status*",
        "",
        f"*Overall Status:* {overall_status}",
        f"*Checked At:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "```",
        header,
        separator,
    ]

    lines.extend(table_rows)
    lines.append("```")

    final_text = "\n".join(lines)

    payload = {"text": final_text}

    bot_response_text = None
    bot_response_status_code = 500

    for _ in range(2):
        try:
            bot_response = requests.post(webhook_url, json=payload, timeout=10)
            bot_response_text = bot_response.text
            bot_response_status_code = bot_response.status_code
        except Exception as e:
            print("Bot Error:", e)
            bot_response_text = None
            bot_response_status_code = 500

        if bot_response_status_code == 200 and bot_response_text:
            break

    if bot_response_status_code == 200:
        print("✅ Message sent successfully")
    else:
        print("❌ Failed to send message")
        print(bot_response_status_code, bot_response_text)

    return bot_response_status_code
def check_api_request(platform_name):
    # message = 'Not Working'
    # result_status = 'No'
    # status_code = 500

    response_text = 500
    response_status_code = None

    for _ in range(5):
        try:
            payload = json.dumps({
                "api_key": "test_xbyte",
                "endpoint": "result",
                "keyword": "maggi masala",
                "zipcode": "560001",
                "platform": f"{platform_name.lower()}"
            })
            # response = requests.get(url)
            response = requests.request("POST", 'https://quickcommerce-india-api.xbyteapi.com/quickcommerce_india',
                                        data=payload)
            response_text = response.text
            response_status_code = response.status_code
        except Exception as e:
            print(e)
            response_text = 500
            response_status_code = None

        if response_status_code == 200 and response_text:
            break
    if response_status_code == 200 and response_text:
        try:
            json_load = json.loads(response_text)

            # Getting Status Code
            try:
                status_code = json_load.get("request_log", {}).get("statusCode") or \
                              json_load.get("request_log", {}).get("response_code") or \
                              json_load.get("status_code") or \
                              response_status_code
            except:
                status_code = response_status_code

            # ========= checking results ============
            try:
                try:
                    result_count = len(json_load['results'])
                except:
                    result_count = 0


            except Exception as e:
                print(e)
                result_count = 0

            result_status = "Yes" if result_count > 0 else "No"
            message = "Working" if str(status_code) in ["200", "408"] else "Not Working"

        except Exception as e:
            message = 'Not Working'
            result_status = 'No'
            status_code = 500
    elif response_status_code == 501 and response_text:
        try:
            json_load = json.loads(response_text)

            # Getting Status Code
            try:
                status_code = json_load.get("request_log", {}).get("statusCode") or \
                              json_load.get("request_log", {}).get("response_code") or \
                              json_load.get("status_code") or \
                              response_status_code
            except:
                status_code = response_status_code

            # ========= checking results ============
            try:
                try:
                    result_count = len(json_load['results'])
                except:
                    result_count = 0


            except Exception as e:
                print(e)
                result_count = 0

            result_status = "Yes" if result_count > 0 else "No"
            message = "Working" if str(status_code) in ["200", "408", '501'] else "Not Working"

        except Exception as e:
            message = 'Not Working'
            result_status = 'No'
            status_code = 500
    else:
        message = 'Not Working'
        result_status = 'No'
        status_code = 500

    # ---------------- Formatting for mail ----------------
    if message == "Working":
        message = f'''<span style='background: #5fedaf;'>{message}</span>'''
        status_code = f'''<span style='background: #5fedaf;'>{status_code}</span>'''
    elif message == "Not Working":
        message = f'''<span style='background: #FF3131;'>{message}</span>'''
        status_code = f'''<span style='background: #FF3131;'>{status_code}</span>'''

    if result_status == "Yes":
        result_status = f'''<span style='background: #5fedaf;'>{result_status}</span>'''
    elif result_status == 'No':
        result_status = f'''<span style='background: #FF3131;'>{result_status}</span>'''

    return status_code, result_status, message


def main_fn(input_list):
    label_arr = []
    list_log_dict = []

    bot_check_list = []

    for main_info in input_list:

        endpoint = main_info.get('endpoint')
        url = main_info.get('platform')
        developer = main_info.get('developer')

        status_code, result_status, message = check_api_request(url)

        dict_main = {
            'Endpoint': f'''<a href="{url}" target="_blank">{endpoint}</a>''',
            'Developer': developer,
            'Deployed': 'AWS',
            'Status': status_code,
            'Message': message,
            'Results': result_status,
            'endpoint_name': endpoint
        }

        # ======== CALL BOT ====================

        dict_bot = {
            'Developer': developer,
            'Deployed': 'AWS',
            'Status': status_code.split("'>")[-1].split('<')[0],
            'Message': message.split("'>")[-1].split('<')[0],
            'Results': result_status.split("'>")[-1].split('<')[0],
            'endpoint_name': endpoint
        }

        bot_check_list.append(dict_bot)

        # ========== MAIN CODE =================

        label_arr.append(dict_main.get("Endpoint", "Unknown"))
        try:
            dict_main.pop("Endpoint")
        except:
            pass
        try:
            dict_main.pop("endpoint_name")
        except:
            pass

        list_log_dict.append(dict_main)

    try:
        list_log_dict = sorted(list_log_dict, key=lambda d: d['Status'])
    except Exception as e:
        print(f"|---------------- Error in sorting: {e} ----------------|")

    # ==================== GOOGLE CHAT BOT ==============================
    try:
        bot_check_list = sorted(bot_check_list, key=lambda d: d['Status'])
    except Exception as e:
        print(f"|---------------- Error in sorting: {e} ----------------|")

    build_message(bot_check_list)
    # ============================= END =================================

    print(f"|--------------------------------- On Mail ---------------------------------|")

    # TODO - Production
    # send_to = []
    # cc = []
    # bcc = []

    # ##TODO - Debug
    send_to = ['viraj.kachchhi@xbyte.io']

    cc = [
        'meet.patel@xbyte.io',
        'heel.patel@xbyte.io',
        'amit.yadav@xbyte.io',
        'viraj.bhalodiya@xbyte.io',
    ]
    bcc = []

    try:
        payload = {
            'df_main': list_log_dict,
            # 'df_main': build_email_text(bot_check_list),
            'df_name': '<b>List of APIs Endpoints</b>',
            'label_arr': label_arr,
            'project_name': 'Quick Commerce API',
            'client_name': '-',
            'graph_flag': 'No',
            'client_io_flag': 'No',
            # 'client_io_flag': 'Yes',
            'Alert_code': '0',
            'pro_active_subject': f'[XB:3619] Quick Commerce India API Working Status [Internal] - Date: {datetime.now().strftime("%Y-%m-%d")}',
            'graph_type': 'bar',
            'to_arr': send_to,
            'cc_arr': cc,
            'bcc_arr': bcc,
        }
        data = json.dumps(payload)
        resp = requests.post(
            url="https://mailapi.xbyteapi.com/exclusive_graph",
            data=data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Mail sent: {resp.text}\nwith status code: {resp.status_code}")
    except Exception as e:
        print(f"Error in sending mail: {e}")


if __name__ == '__main__':
    # linkedin_url = 'https://www.linkedin.com/in/david-trice-6ab95b'

    endpoint_wise_dict = [
        {
            'endpoint': 'Blinkit',
            'platform': f"blinkit",
            'developer': 'Meet Patel'
        },
        {
            'endpoint': 'Instamart',
            'platform': f"instamart",
            'developer': 'Heel Patel'
        },
        {
            'endpoint': 'Amazon Fresh',
            'platform': f"amazon_fresh",
            'developer': 'Kaushal Panchal'
        },
        {
            'endpoint': 'Zepto',
            'platform': f"zepto",
            'developer': 'Viraj Kachchhi'
        },
        {
            'endpoint': 'Big Basket',
            'platform': f"bigbasket",
            'developer': 'Viraj Bhalodiya'
        },
    ]

    main_fn(endpoint_wise_dict)




