import fs from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const outputDir = fileURLToPath(new URL("../outputs/step_02/", import.meta.url));
const previewDir = fileURLToPath(new URL("../outputs/step_02/previews/", import.meta.url));
const outputPath = `${outputDir}lbo_input_template.xlsx`;

const wb = Workbook.create();
const control = wb.worksheets.add("Control");
const historical = wb.worksheets.add("Historical");
const operating = wb.worksheets.add("Operating Cases");
const transaction = wb.worksheets.add("Transaction");
const debtExit = wb.worksheets.add("Debt & Exit");
const dictionary = wb.worksheets.add("Data Dictionary");

const COLORS = {
  navy: "#17365D",
  blue: "#4472C4",
  paleBlue: "#D9EAF7",
  input: "#FFF2CC",
  formula: "#E2F0D9",
  note: "#F2F2F2",
  border: "#B4C6E7",
  text: "#222222",
  red: "#C00000",
  green: "#548235",
  white: "#FFFFFF",
};

const fontName = "Arial";

function baseSheet(sheet, freezeRows = 4, freezeCols = 2) {
  sheet.showGridLines = false;
  sheet.freezePanes.freezeRows(freezeRows);
  sheet.freezePanes.freezeColumns(freezeCols);
  sheet.getRange("A:A").format.columnWidth = 2;
  sheet.getRange("B:B").format.columnWidth = 2;
}

function title(sheet, titleText, subtitle, endCol = "G") {
  sheet.getRange(`C2:${endCol}2`).format.borders = { bottom: { style: "thin", color: COLORS.navy } };
  sheet.getRange("C2").values = [[titleText]];
  sheet.getRange("C2").format.font = { name: fontName, size: 15, bold: true, color: COLORS.navy };
  sheet.getRange("C3").values = [[subtitle]];
  sheet.getRange(`C3:${endCol}3`).format.font = { name: fontName, size: 9, italic: true, color: "#666666" };
}

function section(sheet, range, text) {
  sheet.getRange(range).format.fill = COLORS.navy;
  sheet.getRange(range).format.font = { name: fontName, size: 10, bold: true, color: COLORS.white };
  sheet.getRange(range).format.borders = { preset: "outside", style: "thin", color: COLORS.navy };
  const start = range.split(":")[0];
  sheet.getRange(start).values = [[text]];
}

function header(sheet, range) {
  sheet.getRange(range).format.fill = COLORS.blue;
  sheet.getRange(range).format.font = { name: fontName, size: 10, bold: true, color: COLORS.white };
  sheet.getRange(range).format.horizontalAlignment = "center";
  sheet.getRange(range).format.verticalAlignment = "center";
}

function styleInput(range, numberFormat = null) {
  range.format.fill = COLORS.input;
  range.format.font = { name: fontName, size: 10, color: "#0000FF" };
  if (numberFormat) range.setNumberFormat(numberFormat);
}

function styleFormula(range, numberFormat = null) {
  range.format.fill = COLORS.formula;
  range.format.font = { name: fontName, size: 10, color: COLORS.text };
  if (numberFormat) range.setNumberFormat(numberFormat);
}

const amountFmt = '#,##0.0;(#,##0.0);-';
const pctFmt = '0.0%;(0.0%);-';
const multipleFmt = '0.0x';
const dateFmt = 'dd mmm yyyy';

// Control
baseSheet(control, 5, 2);
title(control, "LBO Input Control", "Meridian Consumer Packaging Pvt. Ltd. | INR crore | Fiscal year ending 31 March", "H");
section(control, "C5:H5", "Model controls");
control.getRange("C6:E12").values = [
  ["Company", "Meridian Consumer Packaging Pvt. Ltd.", "Fictional company"],
  ["Currency", "INR crore", "Values are entered in INR crore"],
  ["Selected scenario", "Base", "Choose Downside, Base, or Investment"],
  ["Entry date", new Date("2026-03-31T00:00:00Z"), "Transaction close date"],
  ["Exit date", new Date("2031-03-31T00:00:00Z"), "Assumed realization date"],
  ["Holding period", null, "Calculated in years"],
  ["Model version", "1.0", "Step 2 input structure"],
];
styleInput(control.getRange("D8"));
control.getRange("D8").dataValidation = { rule: { type: "list", values: ["Downside", "Base", "Investment"] } };
styleInput(control.getRange("D9:D10"), dateFmt);
control.getRange("D11").formulas = [["=YEAR(D10)-YEAR(D9)"]];
styleFormula(control.getRange("D11"), "0");
control.getRange("C14:E17").values = [
  ["Cell color", "Meaning", "Use"],
  ["Yellow / blue font", "Editable input", "Replace only with a supported assumption"],
  ["Green", "Formula or link", "Do not overwrite"],
  ["Red text", "Failed check", "Resolve before using model outputs"],
];
header(control, "C14:E14");
control.getRange("C15:C15").format.fill = COLORS.input;
control.getRange("C16:C16").format.fill = COLORS.formula;
control.getRange("C17:C17").format.font = { color: COLORS.red };
control.getRange("C:C").format.columnWidth = 24;
control.getRange("D:D").format.columnWidth = 40;
control.getRange("E:E").format.columnWidth = 48;
control.tabColor = COLORS.navy;

// Historical
baseSheet(historical, 6, 3);
title(historical, "Historical Financials", "Synthetic financial statements used to establish the LTM entry case", "G");
historical.getRange("C5:G5").values = [["Metric", "FY2024A", "FY2025A", "FY2026A / LTM", "Units"]];
header(historical, "C5:G5");
historical.getRange("C6:G15").values = [
  ["Revenue", 420.0, 472.5, 529.2, "INR crore"],
  ["Revenue growth", null, 0.125, 0.12, "%"],
  ["EBITDA", 63.0, 73.2, 84.7, "INR crore"],
  ["EBITDA margin", 0.15, 0.155, 0.16, "%"],
  ["Capex", 18.9, 20.8, 22.2, "INR crore"],
  ["Capex as % of revenue", 0.045, 0.044, 0.042, "%"],
  ["Net working capital", 54.6, 59.1, 63.5, "INR crore"],
  ["NWC as % of revenue", 0.13, 0.125, 0.12, "%"],
  ["Existing debt", 135.0, 122.0, 110.0, "INR crore"],
  ["Cash", 14.0, 17.0, 20.0, "INR crore"],
];
styleInput(historical.getRange("D6:F15"));
historical.getRange("D6:F6").setNumberFormat(amountFmt);
historical.getRange("D7:F7").setNumberFormat(pctFmt);
historical.getRange("D8:F8").setNumberFormat(amountFmt);
historical.getRange("D9:F9").setNumberFormat(pctFmt);
historical.getRange("D10:F10").setNumberFormat(amountFmt);
historical.getRange("D11:F11").setNumberFormat(pctFmt);
historical.getRange("D12:F12").setNumberFormat(amountFmt);
historical.getRange("D13:F13").setNumberFormat(pctFmt);
historical.getRange("D14:F15").setNumberFormat(amountFmt);
historical.getRange("D6:F15").dataValidation = { rule: { type: "decimal", operator: "greaterThanOrEqual", formula1: 0 } };
historical.getRange("C:C").format.columnWidth = 27;
historical.getRange("D:F").format.columnWidth = 15;
historical.getRange("G:G").format.columnWidth = 16;

// Operating cases
baseSheet(operating, 7, 3);
title(operating, "Operating Cases", "Period-specific forecast drivers by scenario", "I");
operating.getRange("C5:I5").values = [["Scenario / Driver", "FY2027E", "FY2028E", "FY2029E", "FY2030E", "FY2031E", "Units"]];
header(operating, "C5:I5");
const caseRows = [
  ["Downside - Revenue growth", 0.05, 0.04, 0.04, 0.03, 0.03, "%"],
  ["Downside - EBITDA margin", 0.155, 0.155, 0.1575, 0.16, 0.16, "%"],
  ["Downside - Capex / Revenue", 0.045, 0.045, 0.045, 0.045, 0.045, "%"],
  ["Downside - NWC / Revenue", 0.13, 0.13, 0.13, 0.13, 0.13, "%"],
  ["Base - Revenue growth", 0.10, 0.09, 0.08, 0.07, 0.06, "%"],
  ["Base - EBITDA margin", 0.165, 0.17, 0.175, 0.18, 0.185, "%"],
  ["Base - Capex / Revenue", 0.042, 0.041, 0.04, 0.04, 0.04, "%"],
  ["Base - NWC / Revenue", 0.12, 0.12, 0.12, 0.12, 0.12, "%"],
  ["Investment - Revenue growth", 0.13, 0.12, 0.10, 0.09, 0.08, "%"],
  ["Investment - EBITDA margin", 0.17, 0.18, 0.19, 0.195, 0.20, "%"],
  ["Investment - Capex / Revenue", 0.04, 0.04, 0.04, 0.04, 0.04, "%"],
  ["Investment - NWC / Revenue", 0.11, 0.11, 0.11, 0.11, 0.11, "%"],
];
operating.getRange("C6:I17").values = caseRows;
styleInput(operating.getRange("D6:H17"), pctFmt);
operating.getRange("D6:H17").dataValidation = { rule: { type: "decimal", operator: "between", formula1: -0.5, formula2: 1 } };
section(operating, "C20:I20", "Selected case");
operating.getRange("C21:I24").values = [
  ["Revenue growth", null, null, null, null, null, "%"],
  ["EBITDA margin", null, null, null, null, null, "%"],
  ["Capex / Revenue", null, null, null, null, null, "%"],
  ["NWC / Revenue", null, null, null, null, null, "%"],
];
const selectedFormulas = [];
for (let r = 0; r < 4; r++) {
  const row = [];
  for (let c = 0; c < 5; c++) {
    const col = String.fromCharCode(68 + c);
    const downRow = 6 + r;
    const baseRow = 10 + r;
    const invRow = 14 + r;
    row.push(`=IF(Control!$D$8="Downside",${col}${downRow},IF(Control!$D$8="Investment",${col}${invRow},${col}${baseRow}))`);
  }
  selectedFormulas.push(row);
}
operating.getRange("D21:H24").formulas = selectedFormulas;
styleFormula(operating.getRange("D21:H24"), pctFmt);
section(operating, "C27:I27", "Common forecast assumptions");
operating.getRange("C28:E28").values = [["Assumption", "Value", "Units"]];
header(operating, "C28:E28");
operating.getRange("C29:E30").values = [
  ["D&A / Revenue", 0.03, "%"],
  ["Cash tax rate", 0.25, "%"],
];
styleInput(operating.getRange("D29:D30"), pctFmt);
operating.getRange("D29:D30").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 0, formula2: 1 } };
operating.getRange("C:C").format.columnWidth = 32;
operating.getRange("D:H").format.columnWidth = 14;
operating.getRange("I:I").format.columnWidth = 12;

// Transaction
baseSheet(transaction, 5, 2);
title(transaction, "Transaction Assumptions", "Entry valuation and formula-driven sources and uses", "H");
transaction.getRange("C5:F5").values = [["Assumption", "Value", "Units", "Input ID"]];
header(transaction, "C5:F5");
transaction.getRange("C6:F21").values = [
  ["LTM EBITDA", null, "INR crore", "ltm_ebitda"],
  ["Entry EBITDA multiple", 10.0, "x", "entry_multiple"],
  ["Entry enterprise value", null, "INR crore", "entry_enterprise_value"],
  ["Existing debt refinanced", null, "INR crore", "existing_debt"],
  ["Equity purchase price", null, "INR crore", "equity_purchase_price"],
  ["Transaction fee rate", 0.02, "% of EV", "transaction_fee_rate"],
  ["Transaction fees", null, "INR crore", "transaction_fees"],
  ["Minimum cash funded", 15.0, "INR crore", "minimum_cash"],
  ["Initial leverage", 5.0, "x", "initial_leverage"],
  ["New debt raised", null, "INR crore", "new_debt"],
  ["Financing fee rate", 0.02, "% of debt", "financing_fee_rate"],
  ["Financing fees", null, "INR crore", "financing_fees"],
  ["Total uses", null, "INR crore", "total_uses"],
  ["Management rollover", 0.0, "INR crore", "management_rollover"],
  ["Sponsor equity", null, "INR crore", "sponsor_equity"],
  ["Sources / uses check", null, "INR crore", "sources_uses_check"],
];
transaction.getRange("D6").formulas = [["='Historical'!F8"]];
transaction.getRange("D8").formulas = [["=D6*D7"]];
transaction.getRange("D9").formulas = [["='Historical'!F14"]];
transaction.getRange("D10").formulas = [["=D8-D9"]];
transaction.getRange("D12").formulas = [["=D8*D11"]];
transaction.getRange("D15").formulas = [["=D6*D14"]];
transaction.getRange("D17").formulas = [["=D15*D16"]];
transaction.getRange("D18").formulas = [["=SUM(D10,D9,D12,D13,D17)"]];
transaction.getRange("D20").formulas = [["=D18-D15-D19"]];
transaction.getRange("D21").formulas = [["=D15+D19+D20-D18"]];
styleFormula(transaction.getRange("D6"), amountFmt);
styleInput(transaction.getRange("D7"), multipleFmt);
styleFormula(transaction.getRange("D8:D10"), amountFmt);
styleInput(transaction.getRange("D11"), pctFmt);
styleFormula(transaction.getRange("D12"), amountFmt);
styleInput(transaction.getRange("D13"), amountFmt);
styleInput(transaction.getRange("D14"), multipleFmt);
styleFormula(transaction.getRange("D15"), amountFmt);
styleInput(transaction.getRange("D16"), pctFmt);
styleFormula(transaction.getRange("D17:D18"), amountFmt);
styleInput(transaction.getRange("D19"), amountFmt);
styleFormula(transaction.getRange("D20:D21"), amountFmt);
transaction.getRange("D7").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 1, formula2: 30 } };
transaction.getRange("D11:D11").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 0, formula2: 0.1 } };
transaction.getRange("D13:D14").dataValidation = { rule: { type: "decimal", operator: "greaterThanOrEqual", formula1: 0 } };
transaction.getRange("D16:D16").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 0, formula2: 0.1 } };
transaction.getRange("D19:D19").dataValidation = { rule: { type: "decimal", operator: "greaterThanOrEqual", formula1: 0 } };
transaction.getRange("C21:F21").format.font = { bold: true, color: COLORS.text };
transaction.getRange("C21:F21").format.borders = { top: { style: "thin", color: COLORS.navy }, bottom: { style: "double", color: COLORS.navy } };
transaction.getRange("D21").conditionalFormats.add("cellIs", { operator: "notEqual", formula: 0, format: { fill: "#F4CCCC", font: { color: COLORS.red, bold: true } } });
transaction.getRange("C:C").format.columnWidth = 29;
transaction.getRange("D:D").format.columnWidth = 16;
transaction.getRange("E:E").format.columnWidth = 15;
transaction.getRange("F:F").format.columnWidth = 28;

// Debt and exit
baseSheet(debtExit, 5, 2);
title(debtExit, "Debt and Exit Assumptions", "Financing terms, cash sweep policy, and scenario-specific exit assumptions", "J");
section(debtExit, "C5:J5", "Debt tranches");
debtExit.getRange("C6:J6").values = [["Tranche", "Entry leverage", "Initial amount", "Cash interest", "Mandatory amort.", "Maturity", "Cash sweep priority", "Input ID"]];
header(debtExit, "C6:J6");
debtExit.getRange("C7:J9").values = [
  ["Senior term loan", 3.5, null, 0.10, 0.05, "5 years", 1, "senior_term_loan"],
  ["Subordinated debt", 1.5, null, 0.13, 0.00, "5 years / bullet", 2, "subordinated_debt"],
  ["Total", null, null, null, null, "", null, ""],
];
debtExit.getRange("E7").formulas = [["='Transaction'!D6*D7"]];
debtExit.getRange("E8").formulas = [["='Transaction'!D6*D8"]];
debtExit.getRange("D9").formulas = [["=SUM(D7:D8)"]];
debtExit.getRange("E9").formulas = [["=SUM(E7:E8)"]];
debtExit.getRange("C10:J10").values = [["Debt allocation check", null, null, "Must equal zero", "", "", "", "debt_allocation_check"]];
debtExit.getRange("D10").formulas = [["=D9-'Transaction'!D14"]];
debtExit.getRange("E10").formulas = [["=E9-'Transaction'!D15"]];
styleInput(debtExit.getRange("D7:D8"), multipleFmt);
styleFormula(debtExit.getRange("E7:E9"), amountFmt);
styleInput(debtExit.getRange("F7:G8"), pctFmt);
styleInput(debtExit.getRange("H7:I8"));
styleFormula(debtExit.getRange("D9"), multipleFmt);
styleFormula(debtExit.getRange("D10"), multipleFmt);
styleFormula(debtExit.getRange("E10"), amountFmt);
debtExit.getRange("D10:E10").conditionalFormats.add("cellIs", { operator: "notEqual", formula: 0, format: { fill: "#F4CCCC", font: { color: COLORS.red, bold: true } } });
debtExit.getRange("D7:D8").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 0, formula2: 10 } };
debtExit.getRange("F7:G8").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 0, formula2: 1 } };
debtExit.getRange("I7:I8").dataValidation = { rule: { type: "whole", operator: "between", formula1: 1, formula2: 5 } };
section(debtExit, "C12:J12", "Debt policy");
debtExit.getRange("C13:E17").values = [
  ["Cash sweep", 0.75, "%"],
  ["Minimum cash balance", null, "INR crore"],
  ["Revolver commitment", 75.0, "INR crore"],
  ["Interest basis", "Average balance", "Policy"],
  ["Revolver cash interest", 0.12, "%"],
];
debtExit.getRange("D14").formulas = [["='Transaction'!D13"]];
styleInput(debtExit.getRange("D13"), pctFmt);
styleFormula(debtExit.getRange("D14"), amountFmt);
styleInput(debtExit.getRange("D15:D16"));
styleInput(debtExit.getRange("D17"), pctFmt);
debtExit.getRange("D13").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 0, formula2: 1 } };
debtExit.getRange("D17").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 0, formula2: 1 } };
section(debtExit, "C19:J19", "Exit assumptions");
debtExit.getRange("C20:G20").values = [["Scenario", "Exit multiple", "Selling costs", "Exit date", "Holding period"]];
header(debtExit, "C20:G20");
debtExit.getRange("C21:G23").values = [
  ["Downside", 8.5, 0.01, null, null],
  ["Base", 10.0, 0.01, null, null],
  ["Investment", 10.5, 0.01, null, null],
];
debtExit.getRange("F21:F23").formulas = [["=Control!D10"], ["=Control!D10"], ["=Control!D10"]];
debtExit.getRange("G21:G23").formulas = [["=Control!D11"], ["=Control!D11"], ["=Control!D11"]];
styleInput(debtExit.getRange("D21:E23"));
debtExit.getRange("D21:D23").setNumberFormat(multipleFmt);
debtExit.getRange("E21:E23").setNumberFormat(pctFmt);
styleFormula(debtExit.getRange("F21:F23"), dateFmt);
styleFormula(debtExit.getRange("G21:G23"), "0");
debtExit.getRange("D21:D23").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 1, formula2: 30 } };
debtExit.getRange("E21:E23").dataValidation = { rule: { type: "decimal", operator: "between", formula1: 0, formula2: 0.1 } };
debtExit.getRange("C:C").format.columnWidth = 23;
debtExit.getRange("D:G").format.columnWidth = 15;
debtExit.getRange("H:H").format.columnWidth = 20;
debtExit.getRange("I:I").format.columnWidth = 17;
debtExit.getRange("J:J").format.columnWidth = 25;

// Data dictionary
baseSheet(dictionary, 6, 2);
title(dictionary, "Input Data Dictionary", "Field definitions, units, permitted ranges, and workbook locations", "K");
dictionary.getRange("C5:K5").values = [["Input ID", "Sheet", "Cell / Range", "Type", "Units", "Minimum", "Maximum", "Required", "Definition"]];
header(dictionary, "C5:K5");
const dictionaryRows = [
  ["selected_scenario", "Control", "D8", "category", "text", "Downside", "Investment", "Yes", "Scenario used by selected-case formulas"],
  ["entry_date", "Control", "D9", "date", "date", "2026-03-31", "2026-03-31", "Yes", "Transaction closing date"],
  ["exit_date", "Control", "D10", "date", "date", "2031-03-31", "2031-03-31", "Yes", "Sponsor realization date"],
  ["historical_financials", "Historical", "D6:F15", "decimal", "mixed", "0", "None", "Yes", "Three years of operating and balance-sheet history"],
  ["revenue_growth", "Operating Cases", "D6:H17", "decimal", "%", "-50%", "100%", "Yes", "Annual revenue growth by case and year"],
  ["ebitda_margin", "Operating Cases", "D6:H17", "decimal", "%", "0%", "100%", "Yes", "EBITDA as a percentage of revenue"],
  ["capex_rate", "Operating Cases", "D6:H17", "decimal", "%", "0%", "100%", "Yes", "Capital expenditure as a percentage of revenue"],
  ["nwc_rate", "Operating Cases", "D6:H17", "decimal", "%", "0%", "100%", "Yes", "Net working capital as a percentage of revenue"],
  ["entry_multiple", "Transaction", "D7", "decimal", "x", "1.0x", "30.0x", "Yes", "Entry enterprise value divided by LTM EBITDA"],
  ["transaction_fee_rate", "Transaction", "D11", "decimal", "%", "0%", "10%", "Yes", "Transaction fees as a percentage of enterprise value"],
  ["minimum_cash", "Transaction", "D13", "decimal", "INR crore", "0", "None", "Yes", "Cash funded at transaction close"],
  ["initial_leverage", "Transaction", "D14", "decimal", "x", "0.0x", "10.0x", "Yes", "Total new debt divided by LTM EBITDA"],
  ["financing_fee_rate", "Transaction", "D16", "decimal", "%", "0%", "10%", "Yes", "Fees as a percentage of new debt"],
  ["management_rollover", "Transaction", "D19", "decimal", "INR crore", "0", "None", "Yes", "Management equity reinvested at close"],
  ["debt_leverage", "Debt & Exit", "D7:D8", "decimal", "x", "0.0x", "10.0x", "Yes", "Entry leverage allocated to each debt tranche"],
  ["cash_interest", "Debt & Exit", "F7:F8", "decimal", "%", "0%", "100%", "Yes", "Annual cash interest rate by tranche"],
  ["mandatory_amortization", "Debt & Exit", "G7:G8", "decimal", "%", "0%", "100%", "Yes", "Annual repayment as a percentage of original principal"],
  ["cash_sweep_priority", "Debt & Exit", "I7:I8", "integer", "rank", "1", "5", "Yes", "Order in which excess cash repays debt"],
  ["cash_sweep", "Debt & Exit", "D13", "decimal", "%", "0%", "100%", "Yes", "Percentage of excess cash used for optional repayment"],
  ["revolver_commitment", "Debt & Exit", "D15", "decimal", "INR crore", "0", "None", "Yes", "Maximum permitted revolver borrowing"],
  ["interest_basis", "Debt & Exit", "D16", "category", "text", "Average balance", "Average balance", "Yes", "Balance convention used for cash interest"],
  ["exit_multiple", "Debt & Exit", "D21:D23", "decimal", "x", "1.0x", "30.0x", "Yes", "Exit enterprise value divided by exit EBITDA"],
  ["selling_cost_rate", "Debt & Exit", "E21:E23", "decimal", "%", "0%", "10%", "Yes", "Selling costs as a percentage of exit enterprise value"],
  ["da_rate", "Operating Cases", "D29", "decimal", "%", "0%", "100%", "Yes", "Depreciation and amortization as a percentage of revenue"],
  ["cash_tax_rate", "Operating Cases", "D30", "decimal", "%", "0%", "100%", "Yes", "Cash taxes as a percentage of positive EBIT before debt interest"],
  ["revolver_interest_rate", "Debt & Exit", "D17", "decimal", "%", "0%", "100%", "Yes", "Annual cash interest rate on drawn revolver balances"],
];
dictionary.getRange(`C6:K${5 + dictionaryRows.length}`).values = dictionaryRows;
dictionary.getRange("C6:K31").format.borders = { preset: "inside", style: "thin", color: "#E7E6E6" };
dictionary.getRange("C:K").format.verticalAlignment = "top";
dictionary.getRange("C:C").format.columnWidth = 26;
dictionary.getRange("D:D").format.columnWidth = 18;
dictionary.getRange("E:E").format.columnWidth = 15;
dictionary.getRange("F:F").format.columnWidth = 12;
dictionary.getRange("G:G").format.columnWidth = 14;
dictionary.getRange("H:I").format.columnWidth = 13;
dictionary.getRange("J:J").format.columnWidth = 11;
dictionary.getRange("K:K").format.columnWidth = 44;
dictionary.getRange("K6:K31").format.wrapText = true;

// Shared formatting and formula/check emphasis
for (const sheet of [control, historical, operating, transaction, debtExit, dictionary]) {
  const used = sheet.getUsedRange();
  used.format.verticalAlignment = "center";
}
transaction.getRange("C18:D18").format.font = { bold: true, color: COLORS.text };
transaction.getRange("C18:D18").format.borders = { top: { style: "thin", color: COLORS.navy } };
debtExit.getRange("C9:J9").format.font = { bold: true, color: COLORS.text };
debtExit.getRange("C9:J9").format.borders = { top: { style: "thin", color: COLORS.navy }, bottom: { style: "double", color: COLORS.navy } };

await fs.mkdir(outputDir, { recursive: true });
await fs.mkdir(previewDir, { recursive: true });
const exported = await SpreadsheetFile.exportXlsx(wb);
await exported.save(outputPath);

const sheetsToRender = ["Control", "Historical", "Operating Cases", "Transaction", "Debt & Exit", "Data Dictionary"];
for (const name of sheetsToRender) {
  const rendered = await wb.render({ sheetName: name, autoCrop: "all", scale: 1.2, format: "png" });
  const bytes = new Uint8Array(await rendered.arrayBuffer());
  await fs.writeFile(`${previewDir}${name.replaceAll(" ", "_").replaceAll("&", "and")}.png`, bytes);
}

const inspect = await wb.inspect({
  kind: "table",
  range: "Transaction!C5:F21",
  include: "values,formulas",
  tableMaxRows: 25,
  tableMaxCols: 8,
});
console.log(inspect.ndjson);
const errors = await wb.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",
  options: { useRegex: true, maxResults: 300 },
  summary: "final formula error scan",
});
console.log(errors.ndjson);
console.log(`OUTPUT=${outputPath}`);
