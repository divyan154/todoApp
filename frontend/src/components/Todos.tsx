import { useEffect, useState, createContext } from "react";
import {
  Box,
  Container,
  Flex,
  Input,
  Stack,
  Text,
  IconButton,
  Spinner,
  Badge,
  HStack,
  Card,
} from "@chakra-ui/react";
import { FiTrash2, FiCheck, FiX, FiEdit2 } from "react-icons/fi";
import AddTodo from "./AddTodo";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

interface Todo {
  id: number;
  item: string;
  completed: boolean;
  created_at: string;
}

interface TodosContextType {
  todos: Todo[];
  fetchTodos: () => Promise<void>;
}

export const TodosContext = createContext<TodosContextType>({
  todos: [],
  fetchTodos: async () => {},
});

export default function Todos() {
  const [todos, setTodos] = useState<Todo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editText, setEditText] = useState("");

  const fetchTodos = async () => {
    try {
      setError(null);
      const response = await fetch(`${API_URL}/todos`);
      if (!response.ok) throw new Error("Failed to fetch todos");
      const data = await response.json();
      setTodos(data.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  const toggleComplete = async (id: number, completed: boolean) => {
    try {
      const response = await fetch(`${API_URL}/todos/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ completed: !completed }),
      });
      if (!response.ok) throw new Error("Failed to update todo");
      await fetchTodos();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update todo");
    }
  };

  const deleteTodo = async (id: number) => {
    try {
      const response = await fetch(`${API_URL}/todos/${id}`, {
        method: "DELETE",
      });
      if (!response.ok) throw new Error("Failed to delete todo");
      await fetchTodos();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete todo");
    }
  };

  const startEdit = (todo: Todo) => {
    setEditingId(todo.id);
    setEditText(todo.item);
  };

  const cancelEdit = () => {
    setEditingId(null);
    setEditText("");
  };

  const saveEdit = async (id: number) => {
    if (!editText.trim()) return;

    try {
      const response = await fetch(`${API_URL}/todos/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item: editText }),
      });
      if (!response.ok) throw new Error("Failed to update todo");
      await fetchTodos();
      setEditingId(null);
      setEditText("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update todo");
    }
  };

  useEffect(() => {
    fetchTodos();
  }, []);

  return (
    <TodosContext.Provider value={{ todos, fetchTodos }}>
      <Container maxW="container.md" pt="100px" pb="50px">
        <AddTodo />

        {error && (
          <Box
            bg="red.500"
            color="white"
            p={3}
            borderRadius="md"
            mb={4}
            mt={4}
          >
            {error}
          </Box>
        )}

        {loading ? (
          <Flex justify="center" align="center" minH="200px">
            <Spinner size="xl" color="blue.500" />
          </Flex>
        ) : todos.length === 0 ? (
          <Box textAlign="center" py={10}>
            <Text fontSize="lg" color="gray.500">
              No todos yet. Add one above to get started!
            </Text>
          </Box>
        ) : (
          <Stack gap={3} mt={6}>
            {todos.map((todo) => (
              <Card.Root key={todo.id} variant="outline">
                <Card.Body p={4}>
                  {editingId === todo.id ? (
                    <Flex gap={2} align="center">
                      <Input
                        value={editText}
                        onChange={(e) => setEditText(e.target.value)}
                        onKeyPress={(e) => {
                          if (e.key === "Enter") saveEdit(todo.id);
                          if (e.key === "Escape") cancelEdit();
                        }}
                        autoFocus
                        flex={1}
                      />
                      <IconButton
                        aria-label="Save"
                        onClick={() => saveEdit(todo.id)}
                        colorScheme="green"
                        size="sm"
                      >
                        <FiCheck />
                      </IconButton>
                      <IconButton
                        aria-label="Cancel"
                        onClick={cancelEdit}
                        variant="ghost"
                        size="sm"
                      >
                        <FiX />
                      </IconButton>
                    </Flex>
                  ) : (
                    <Flex justify="space-between" align="center" gap={3}>
                      <Flex align="center" gap={3} flex={1}>
                        <IconButton
                          aria-label={
                            todo.completed
                              ? "Mark as incomplete"
                              : "Mark as complete"
                          }
                          onClick={() => toggleComplete(todo.id, todo.completed)}
                          colorScheme={todo.completed ? "green" : "gray"}
                          variant={todo.completed ? "solid" : "outline"}
                          size="sm"
                        >
                          <FiCheck />
                        </IconButton>
                        <Text
                          flex={1}
                          textDecoration={todo.completed ? "line-through" : "none"}
                          color={todo.completed ? "gray.500" : "inherit"}
                          fontSize="md"
                        >
                          {todo.item}
                        </Text>
                      </Flex>
                      <HStack gap={2}>
                        {todo.completed && (
                          <Badge colorScheme="green" variant="subtle">
                            Done
                          </Badge>
                        )}
                        <IconButton
                          aria-label="Edit todo"
                          onClick={() => startEdit(todo)}
                          variant="ghost"
                          size="sm"
                          colorScheme="blue"
                        >
                          <FiEdit2 />
                        </IconButton>
                        <IconButton
                          aria-label="Delete todo"
                          onClick={() => deleteTodo(todo.id)}
                          variant="ghost"
                          size="sm"
                          colorScheme="red"
                        >
                          <FiTrash2 />
                        </IconButton>
                      </HStack>
                    </Flex>
                  )}
                </Card.Body>
              </Card.Root>
            ))}
          </Stack>
        )}

        {todos.length > 0 && (
          <Box mt={6} textAlign="center">
            <Text fontSize="sm" color="gray.500">
              {todos.filter((t) => t.completed).length} of {todos.length}{" "}
              completed
            </Text>
          </Box>
        )}
      </Container>
    </TodosContext.Provider>
  );
}
