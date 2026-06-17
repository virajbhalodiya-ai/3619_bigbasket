import datetime
import json
import pandas as pd
import requests


# ---------------------------------
# FLATTEN NESTED detail_data
# ---------------------------------
def flatten_detail_data(df: pd.DataFrame):
    if "detail_data" in df.columns:
        detail_df = pd.json_normalize(df["detail_data"])
        detail_df.columns = ["detail_data." + col for col in detail_df.columns]
        df = pd.concat([df.drop(columns=["detail_data"]), detail_df], axis=1)
    return df


# ---------------------------------
# BUILD QA RESULT (NEW FORMAT)
# ---------------------------------
def build_qa_result(df, column, rule_name, invalid_df, id_col='id'):
    total_count = len(df)
    affected_count = len(invalid_df)

    status = "FAIL" if affected_count > 0 else "PASS"

    example_values = []
    if affected_count > 0 and id_col in invalid_df.columns:
        example_values = invalid_df[id_col].astype(str).head(5).tolist()

    return {
        'column': column,
        'Rule Name': rule_name,
        'Total Count': total_count,
        'QA Status': status,
        'Affected Count': affected_count,
        'example ids': ", ".join(example_values)
    }


# ---------------------------------
# QA FUNCTION (UPDATED)
# ---------------------------------
def qa_check_products(df: pd.DataFrame):
    qa_results = []

    if df.empty:
        return [{
            'column': 'data',
            'Rule Name': 'empty dataframe',
            'Total Count': 0,
            'QA Status': 'FAIL',
            'Affected Count': 0,
            'example ids': ''
        }]

    # -------------------------
    # REQUIRED FIELDS
    # -------------------------
    required_fields = [
        "rank", "id", "product_title", "Pincode",
        "availability", "msrp",
        "Platform url of the SKU",
        "detail_data.run_date",
        "detail_data.sell_price",
        "detail_data.shipped_by",
        "detail_data.sold_by"
    ]

    for col in required_fields:
        if col in df.columns:
            invalid = df[df[col].isna() | (df[col].astype(str).str.strip() == "")]
            qa_results.append(build_qa_result(df, col, "missing values check", invalid))
        else:
            qa_results.append({
                'column': col,
                'Rule Name': 'missing column',
                'Total Count': len(df),
                'QA Status': 'FAIL',
                'Affected Count': len(df),
                'example ids': 'N/A'
            })

    # -------------------------
    # TYPE CHECKS
    # -------------------------
    rank_invalid = pd.to_numeric(df["rank"], errors="coerce").isna()
    qa_results.append(build_qa_result(df, "rank", "integer validation", df[rank_invalid]))

    id_invalid = ~df["id"].map(lambda x: isinstance(x, str))
    qa_results.append(build_qa_result(df, "id", "string validation", df[id_invalid]))

    # -------------------------
    # ENUM CHECK
    # -------------------------
    valid_availability = ["Available", "Out of Stock"]
    invalid = ~df["availability"].isin(valid_availability)
    qa_results.append(build_qa_result(df, "availability", "enum validation", df[invalid]))

    # -------------------------
    # URL CHECK
    # -------------------------
    invalid = df[
        df["Platform url of the SKU"].isna() |
        ~df["Platform url of the SKU"].str.startswith("http", na=False)
    ]
    qa_results.append(build_qa_result(df, "Platform url of the SKU", "url validation", invalid))

    # -------------------------
    # PRICE CHECK
    # -------------------------
    msrp_numeric = pd.to_numeric(df["msrp"], errors="coerce")
    qa_results.append(build_qa_result(df, "msrp", "numeric validation", df[msrp_numeric.isna()]))

    qa_results.append(build_qa_result(df, "msrp", "negative price check", df[msrp_numeric < 0]))

    if "detail_data.sell_price" in df.columns:
        sell_numeric = pd.to_numeric(df["detail_data.sell_price"], errors="coerce")
        qa_results.append(build_qa_result(df, "detail_data.sell_price", "numeric validation", df[sell_numeric.isna()]))

    # -------------------------
    # DATE FORMAT
    # -------------------------
    if "detail_data.run_date" in df.columns:
        invalid = df[
            ~df["detail_data.run_date"].astype(str).str.match(
                r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", na=False
            )
        ]
        qa_results.append(build_qa_result(df, "detail_data.run_date", "date format validation", invalid))

    # -------------------------
    # BULLETS LIST CHECK
    # -------------------------
    if "detail_data.bullets" in df.columns:
        invalid = df[
            ~df["detail_data.bullets"].apply(lambda x: isinstance(x, list) or pd.isnull(x))
        ]
        qa_results.append(build_qa_result(df, "detail_data.bullets", "list validation", invalid))

    # -------------------------
    # SORT FAIL FIRST
    # -------------------------
    qa_results = sorted(
        qa_results,
        key=lambda x: 0 if x['QA Status'] == 'FAIL' else 1
    )

    # -------------------------
    # HTML STATUS FORMAT
    # -------------------------
    for item in qa_results:
        if item['QA Status'] == 'FAIL':
            item['QA Status'] = "<span style='background: #FF3131;'>FAIL</span>"
        else:
            item['QA Status'] = "<span style='background: #5fedaf;'>PASS</span>"

    return qa_results


# ---------------------------------
# MAIN
# ---------------------------------
if __name__ == '__main__':
    from config import collection_1

    query = {'timestamp': {'$ne': None}}

    projection = {
        "rank": 1,
        "id": 1,
        "product_title": 1,
        "brand": 1,
        "category": 1,
        "Pincode": 1,
        "availability": 1,
        "msrp": 1,
        "main_image": 1,
        "thumbnail_image_url": 1,
        "detail_page_images": 1,
        "Platform url of the SKU": 1,
        "detail_data": 1
    }

    data = collection_1.find(query, projection)
    df = pd.DataFrame(list(data))

    df = flatten_detail_data(df)
    df.columns = df.columns.str.strip()

    qa_results = qa_check_products(df)

    # -------------------------
    # FINAL OUTPUT FORMAT
    # -------------------------Current Keyword Statistics
    label_arr = [item['column'] for item in qa_results]

    df_main = [
        {k: v for k, v in item.items() if k != 'column'}
        for item in qa_results
    ]

    # -------------------------
    # MAIL CONFIG
    # -------------------------
    to_arr = ['viraj.bhalodiya@xbyte.io']
    cc_arr = ['amit.yadav@xbyte.io','meet.patel@xbyte.io','viraj.kachchhi@xbyte.io','parth.golakiya@xbyte.io','harsh.k.patel@xbyte.io','kaushal.panchal@xbyte.io']
    # cc_arr = ['kaushal.panchal@xbyte.io']
    # cc_arr = []
    bcc_arr = []

    try:
        payload = {
            'df_main': df_main,
            'df_name': '<b>API Details</b>',
            'label_arr': label_arr,
            'project_name': '[Bigbasket Auto QA][XB:3619] Quick Commerce India API',
            'client_name': '-',
            'graph_flag': 'No',
            'client_io_flag': 'Yes',
            'Alert_code': '3801',
            'pro_active_subject': f'[XB:3619] Quick Commerce India API Auto QA Bigbasket- {datetime.datetime.now().strftime("%d-%m-%Y")}', #todo :: write your platform name
            'graph_type': 'bar',
            'to_arr': to_arr,
            'cc_arr': cc_arr,
            'bcc_arr': bcc_arr,
        }

        resp = requests.post(
            url="http://192.168.0.39:5020/exclusive_graph/",
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"}
        )

        print(f"Mail sent: {resp.text}\nStatus: {resp.status_code}")

    except Exception as e:
        print(f"Error sending mail: {e}")