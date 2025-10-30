import React, { useState, useContext } from "react";
import { Input, Button, Flex, Box } from "@chakra-ui/react";
import { FiPlus } from "react-icons/fi";
import { TodosContext } from "./Todos";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function AddTodo() {
  const [item, setItem] = useState("");
  const [loading, setLoading] = useState(false);
  const { fetchTodos } = useContext(TodosContext);

  const handleInput = (event: React.ChangeEvent<HTMLInputElement>) => {
    setItem(event.target.value);
  };

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (!item.trim()) return;

    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/todos`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item: item.trim() }),
      });

      if (!response.ok) throw new Error("Failed to add todo");

      setItem("");
      await fetchTodos();
    } catch (error) {
      console.error("Error adding todo:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <form onSubmit={handleSubmit}>
        <Flex gap={2}>
          <Input
            value={item}
            type="text"
            placeholder="What needs to be done?"
            aria-label="Add a todo item"
            onChange={handleInput}
            disabled={loading}
            size="lg"
            flex={1}
          />
          <Button
            type="submit"
            colorScheme="blue"
            disabled={loading || !item.trim()}
            size="lg"
            px={8}
          >
            <FiPlus />
            Add
          </Button>
        </Flex>
      </form>
    </Box>
  );
}
