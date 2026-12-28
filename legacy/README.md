# Paper Petri Dish

A petri dish on your computer. PDFs in a folder grow dust, spots, and then mold if you do not open them from here. Opening one clears the colonies.

The program does not read the PDF text and does not upload any file. Windows usually does not store a real “last opened” time, so a paper counts as read only when it is opened from this dish. On the first scan, a file that has never been opened here uses its **modified date** as the moment it went into the dish, so PDFs downloaded earlier already carry growth.

The four stages follow the shape of Ebbinghaus’s forgetting curve. The original experiment measured time saved when relearning: about 34% remained after 1 day, 28% after 2 days, 25% after 6 days, and 21% after 31 days. The curve drops quickly and then flattens, so the picture stops changing after 6 days. The 20-minute, 1-hour, and 9-hour points all sit inside “the same day,” because this dish counts in days.

| Not opened from the dish | Look |
|---|---|
| The same day | Clear |
| 1 full day, and not yet 2 | Dust |
| 2 full days, and not yet 6 | Spots |
| 6 full days or more | Mold |

The record is written to `.paper-mold.json` in that folder. Deleting the file starts the count again from the modified date.

## Run

```bash
python app.py
```

The browser opens `http://127.0.0.1:8765`. Enter the folder that holds the PDFs and press Scan. A path that scans successfully is remembered in this browser; click it to open that folder again, and click the × beside it to forget it. Use 中文 / English at the top of the page to switch language. Close the terminal window to stop.

---

# 论文培养皿

本地培养皿。一个文件夹里的 PDF 若未从这里点开，琼脂上会落尘、长霉斑，然后发霉。点开后菌落清掉。

程序不读取 PDF 正文，也不把文件上传到任何地方。Windows 通常不记录真实的「上次打开」，所以只有从这只培养皿点开才算读过。第一次扫描时，还没点开过的文件用**文件修改日期**当作放进皿里的起点，因此以前就下载的 PDF 会直接带菌。

四档按艾宾浩斯遗忘曲线的形状来排。原实验测的是重学时省下的时间：1 天约剩 34%，2 天约 28%，6 天约 25%，31 天约 21%。曲线先陡后平，所以满 6 天之后样子不再升级。20 分钟、1 小时、9 小时这些测点都落在「当天」里，因为这里只记到天。

| 未从培养皿打开 | 样子 |
|---|---|
| 当天 | 干净 |
| 满 1 天、未满 2 天 | 落尘 |
| 满 2 天、未满 6 天 | 霉斑 |
| 满 6 天 | 发霉 |

记录写在该文件夹里的 `.paper-mold.json`。删掉这个文件会按修改日期重新起算。

## 运行

```bash
python app.py
```

浏览器会打开 `http://127.0.0.1:8765`。填入 PDF 所在文件夹的路径，按扫描。扫描成功的地址会记在这个浏览器里，下次点一下即可打开；点地址旁边的 × 会忘掉它。页面右上角可在中文和 English 之间切换。关闭运行窗口即停止。
