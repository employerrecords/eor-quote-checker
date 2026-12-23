# EOR Quote Checker

Check the contract terms in an Employer of Record (EOR) quote before you sign. The monthly fee is the easy part to compare. Deposits, FX markup, exit fees, minimum terms and notice periods are where two similar quotes drift apart.

Built by [HRStacks](https://www.hrstacks.com/) and [EmployerRecords](https://employerrecords.com/), two sites that review and compare HR software and EOR providers.

## What It Does

You enter the terms from a quote. For each one, the checker says whether it is fine, worth questioning or missing, and lists the questions to send back to the provider.

It does not call a quote "fair". It only reads what you give it, and it does not include provider pricing data.

## Run It

Python 3.8 or later. Nothing to install.

```bash
python quote_checker.py examples/sample_quote.json
```

Leave out any term your quote does not mention. It will be reported as missing.

## Use It in an AI Assistant (MCP)

Add this to your MCP client's configuration, using the full path on your machine:

```json
{
  "mcpServers": {
    "eor-quote-checker": {
      "command": "python",
      "args": ["/full/path/to/mcp_server.py"]
    }
  }
}
```

Then ask: "Check this EOR quote" and paste the terms. The assistant calls `check_eor_quote`.

## How Terms Are Judged

| Term | Worth Questioning When |
| --- | --- |
| Deposit | More than one month |
| FX markup | Above 0% |
| Setup fee | Above $0 |
| Exit fee | Above $0 |
| Minimum term | Longer than one month |
| Notice period | Longer than 30 days |

These are rules of thumb for a first read, not legal advice. Statutory notice and severance depend on the employee's country and apply whatever the provider's contract says.

## Further Reading

- [Best Employer of Record Solutions](https://employerrecords.com/best-employer-of-record-solutions/)
- [EOR Pricing Index](https://employerrecords.com/eor-pricing-index/)
- [EOR Cost Calculator](https://employerrecords.com/employer-of-record-eor-cost-calculator/)
- [HR software reviews on HRStacks](https://www.hrstacks.com/)

## License

MIT
