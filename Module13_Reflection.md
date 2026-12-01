# Module 13 Reflection

In Module 13, I learned how JWT authentication works and how a front-end application can communicate with a FastAPI backend. I added registration and login pages and connected them to the existing user routes. I also learned how to store the JWT token in the browser using localStorage.

One challenge I had was connecting the application to the correct PostgreSQL database. At first, the application could not find the DATABASE_URL environment variable. Later, the tests were connected to the regular database instead of the test database. I learned how important environment variables are and why automated tests should use a separate test database.

Another important part of this module was Playwright testing. I created tests for successful registration and login, short passwords, and incorrect login credentials. The tests helped me confirm that the application worked correctly from the user's point of view. All four Module 13 Playwright tests passed.

I also updated the GitHub Actions workflow so that it installs Playwright and Chromium, runs the automated tests, builds the Docker image, scans it with Trivy, and pushes the image to Docker Hub after all checks pass.

This module helped me understand how authentication, front-end validation, automated testing, and CI/CD work together. I think these skills will be useful in future web development projects because they can help make applications more secure and reliable.