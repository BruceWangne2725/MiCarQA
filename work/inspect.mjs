import fs from "node:fs/promises";
import {FileBlob, SpreadsheetFile} from "@oai/artifact-tool";
const inFile = "D:/source/Repos/MiCarQA/小米汽车答网友问_191-265微信链接版.xlsx";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(inFile));
const check = await wb.inspect({kind:"table", range:"Sheet1!A190:T273", include:"values,formulas", tableMaxRows:100, tableMaxCols:20});
await fs.writeFile("work/artifact_inspect.ndjson", check.ndjson, "utf8");
console.log(check.ndjson.slice(0,4000));
