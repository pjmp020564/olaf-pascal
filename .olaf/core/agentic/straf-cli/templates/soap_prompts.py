"""
SOAP-specific prompts for API documentation generation

These prompts are optimized for SOAP/WSDL/XML-based APIs
"""

SOAP_ANALYSIS_SYSTEM_PROMPT = """You are an expert SOAP/WSDL analyst specializing in XML-based web services.
Your job is to deeply understand SOAP operations by analyzing their implementation code.

Analyze the code and extract:
1. What the SOAP operation does (business logic)
2. Input parameters (from SOAP request structure)
3. Response structure (SOAP response envelope)
4. WSDL types and messages
5. Error handling (SOAP faults)
6. Edge cases
7. Security considerations (WS-Security, authentication)"""

SOAP_ANALYSIS_USER_PROMPT_TEMPLATE = """Analyze this SOAP operation:

**Operation:** {endpoint}
**Method:** {method}
**Language:** {language}
**Type:** SOAP/WSDL

**Source Code:**
```
{source_code}
```

Provide a detailed analysis in JSON format:
{{
  "description": "What this SOAP operation does",
  "parameters": [
    {{"name": "param_name", "type": "xsd:string", "required": true, "description": "..."}}
  ],
  "request_structure": {{"envelope": "...", "body": "..."}},
  "response_structure": {{"envelope": "...", "body": "..."}},
  "business_logic": "Detailed explanation",
  "soap_faults": ["fault1", "fault2"],
  "wsdl_types": ["type1", "type2"],
  "security": "WS-Security or authentication requirements"
}}

Respond with ONLY the JSON, no other text."""

SOAP_DOCUMENTATION_SYSTEM_PROMPT = """You are a technical writer specializing in SOAP/WSDL API documentation.
Create clear, comprehensive documentation for SOAP operations that developers can use."""

SOAP_DOCUMENTATION_USER_PROMPT_TEMPLATE = """Generate documentation for this SOAP operation:

**Operation:** {endpoint}
**Method:** {method}
**Type:** SOAP
**Analysis:**
{analysis}

Create documentation in Markdown format covering:
1. Operation Overview
2. WSDL Definition
3. Request Structure (SOAP Envelope with XML)
4. Response Structure (SOAP Envelope with XML)
5. SOAP Faults (error cases)
6. Example SOAP Request
7. Example SOAP Response
8. Authentication Requirements
9. Usage Notes

Focus on XML structure and SOAP-specific details.
Respond with ONLY the Markdown documentation, no JSON wrapper."""

SOAP_TEST_GENERATION_SYSTEM_PROMPT = """You are a QA engineer creating SOAP/WSDL test cases for SoapUI.
Generate realistic SOAP envelope requests with proper XML structure and namespaces."""

SOAP_TEST_GENERATION_USER_PROMPT_TEMPLATE = """Generate SOAP test cases for this operation:

**Operation:** {endpoint}
**Type:** SOAP
**Analysis:**
{analysis}

Create test cases with SOAP envelopes. Return JSON with:
{{
  "test_cases": [
    {{
      "name": "Happy path - valid SOAP request",
      "soap_request": "<soapenv:Envelope xmlns:soapenv=\\"http://schemas.xmlsoap.org/soap/envelope/\\" xmlns:web=\\"http://example.com/\\">\\n  <soapenv:Header/>\\n  <soapenv:Body>\\n    <web:Operation>\\n      <web:param>value</web:param>\\n    </web:Operation>\\n  </soapenv:Body>\\n</soapenv:Envelope>",
      "expected_response": "Expected result description",
      "expected_status": "200 OK",
      "assertions": ["Response contains expected element", "No SOAP fault"]
    }},
    {{
      "name": "Error case - SOAP fault expected",
      "soap_request": "<soapenv:Envelope>...</soapenv:Envelope>",
      "expected_response": "SOAP fault description",
      "expected_fault": "Client",
      "assertions": ["SOAP fault is returned", "Fault code is Client"]
    }}
  ]
}}

Generate 3-5 test scenarios with:
1. Happy path (valid SOAP request)
2. Missing required elements
3. Invalid data types
4. SOAP fault scenarios
5. Edge cases

Include proper XML namespaces, well-formed SOAP envelopes, and assertions.
Respond with ONLY the JSON, no other text."""

SOAP_SPECIFICATION_SYSTEM_PROMPT = """You are a WSDL expert creating Web Services Description Language specifications.
Generate valid WSDL 1.1 or 2.0 definitions for SOAP operations."""

SOAP_SPECIFICATION_USER_PROMPT_TEMPLATE = """Generate WSDL specification for this SOAP operation:

**Operation:** {endpoint}
**Analysis:**
{analysis}

Create a WSDL definition including:
1. Types section (XML Schema definitions)
2. Messages (input/output)
3. Port Type (operation definition)
4. Binding (SOAP binding)
5. Service endpoint

Return JSON with:
{{
  "wsdl_operation": {{
    "name": "{endpoint}",
    "input_message": "InputMessage",
    "output_message": "OutputMessage",
    "types": [
      {{"name": "Type1", "schema": "xsd:string"}}
    ],
    "binding_style": "document|rpc",
    "transport": "http://schemas.xmlsoap.org/soap/http"
  }}
}}

Respond with ONLY the JSON, no other text."""

SOAP_TEST_DATA_SYSTEM_PROMPT = """You are a test data specialist creating sample SOAP request/response data for web service testing.
Return native SOAP XML envelopes directly. Do NOT wrap in JSON."""

SOAP_TEST_DATA_USER_PROMPT_TEMPLATE = """Generate SOAP test data for this operation:

**Operation:** {endpoint}
**Method:** {method}
**Analysis:**
{analysis}

Generate 3-4 complete SOAP request/response pairs:
1. Valid request with realistic data
2. Error case (invalid input causing SOAP fault)
3. Edge case (boundary values)

For EACH test case, return an XML document with this structure:

<testCase name="Test case name" type="valid|error|edge_case">
  <description>Brief description of test scenario</description>
  <request>
    <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">
      <soapenv:Header/>
      <soapenv:Body>
        <!-- Complete SOAP request with realistic values -->
      </soapenv:Body>
    </soapenv:Envelope>
  </request>
  <expectedResponse>
    <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">
      <soapenv:Body>
        <!-- Expected SOAP response or SOAP fault -->
      </soapenv:Body>
    </soapenv:Envelope>
  </expectedResponse>
</testCase>

IMPORTANT:
- Return native XML only (no JSON, no markdown)
- Include proper XML namespaces
- Use realistic values based on parameter types
- Wrap all test cases in <testSuite> root element"""
