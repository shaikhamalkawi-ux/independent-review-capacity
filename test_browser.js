const assert=require("node:assert/strict"),{solve}=require("./solver.js");
const rows=require("./browser_cases.json");for(const row of rows){const y=solve(row.input);assert.equal(y.threshold,row.threshold,JSON.stringify(row.input));assert.equal(y.lowerBound,row.lowerBound);assert.equal(y.decision,row.decision);}
console.log(rows.length+" JS/Python parity cases passed.");
