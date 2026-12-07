# Module 14 Reflection

In Module 14, I completed the BREAD functionality for calculations and connected it to JWT authentication. I learned how to protect API routes so that each user can only browse, read, edit, add, and delete their own calculations.

One important change was removing the user ID from the calculation request sent by the browser. Instead, the backend gets the user ID from the authenticated JWT token. This helped me understand why the server should not trust the client to decide which user owns a record.

I also created a front-end page for managing calculations. The page allows users to create calculations, view saved calculations, read details, edit records, and delete records. I added client-side validation for numeric input and division by zero.

Playwright testing was another important part of this module. I created an end-to-end test for the complete BREAD workflow and negative tests for division by zero, unauthorized page access, and invalid JWT tokens. All four Module 14 Playwright tests passed. The complete project test suite passed with 83 tests and 93% overall code coverage.

Finally, I updated the GitHub Actions workflow so that the Module 14 branch runs automated tests, Playwright tests, Docker build and security scanning, and Docker Hub deployment. This module helped me understand how authentication, authorization, front-end development, database ownership, automated testing, and CI/CD work together in a complete web application.
