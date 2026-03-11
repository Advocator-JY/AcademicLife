import requests
import pandas as pd
import time

# 高德API参数
key = "f54a5b0277675b4a82ba7d025e58d6e2"  # 注意：密钥不要公开，避免滥用
url = "https://restapi.amap.com/v3/geocode/geo"

# 读取Excel数据
df = pd.read_excel(r"C:\Users\27722\Desktop\XY.xlsx")

# 请求参数
max_retries = 3
retry_delay = 1  # 秒
request_interval = 0.5  # 秒

failed_addresses = []

for index, row in df.iterrows():
    address = row["地址"]
    # 补充地址前缀（根据实际区域调整，例如“河南省”）
    full_address = f"河南省{address}"
    params = {
        "address": full_address,
        "key": key,
    }
    for attempt in range(max_retries):
        try:
            response = requests.get(url, params=params)
            result = response.json()
            if result["status"] == "1" and result["geocodes"]:
                location = result["geocodes"][0]["location"]
                lng, lat = location.split(",")
                # 转换为浮点数后赋值
                df.at[index, "经度"] = float(lng)
                df.at[index, "纬度"] = float(lat)
                break
            else:
                print(f"地址 {full_address} 第{attempt + 1}次尝试失败：{result.get('info')},返回结果：{result}")
                time.sleep(retry_delay)
        except Exception as e:
            print(f"请求异常：{e}")
            time.sleep(retry_delay)
    else:
        df.at[index, "经度"] = "失败"
        df.at[index, "纬度"] = "失败"
        failed_addresses.append(full_address)  # 保存完整地址便于排查

    time.sleep(request_interval)

# 保存结果
df.to_excel("XY_XY.xlsx", index=False)

# 保存失败地址（指定UTF-8编码）
if failed_addresses:
    with open("failed_addresses.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(failed_addresses))
    print(f"有{len(failed_addresses)}个地址解析失败，已保存到文件。")