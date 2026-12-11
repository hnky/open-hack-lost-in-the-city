# What is a custom tool?

A custom tool is a function you write for a task your agent needs to perform.
You give the agent the function and a description of when to use it.
When the agent calls the tool, your Python code runs and sends the result
back to the agent.

For the Note Reader, the input is the note's image URL. Your function sends
the image to a vision model and returns what it read. The tool doesn't play
the game or submit an answer: your player agent does that with the Game MCP Server.
