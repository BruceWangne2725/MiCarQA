import {FileBlob, SpreadsheetFile} from "@oai/artifact-tool";
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load("D:/source/Repos/MiCarQA/小米汽车答网友问_191-265微信链接版.xlsx"));
for (const rg of ["A199:C273","A1:C10"]) { const x=await wb.inspect({kind:"table",range:`Sheet1!${rg}`,include:"values",tableMaxRows:100,tableMaxCols:5}); console.log(rg, x.ndjson); }
