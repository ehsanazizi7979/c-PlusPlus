// Chapter 25 demo: Customizing and Extending the Standard Library.
// A runnable edition of the chapter's case studies: a constrained find_all()
// algorithm (legacy + modernized with projections/sentinels), and a (slightly
// simplified) Standard Library-style directed_graph<T> container with its own
// bidirectional iterator, reverse iterators, initializer-list and range
// interfaces, plus the four end-of-chapter exercises.
// (Containers here live in one translation unit instead of C++20 modules;
// nodes_adjacent_to() returns values directly since the book omits the
// const_adjacent_nodes_iterator_impl code. std::println/std::format replaced
// with iostreams: g++ 12 has no <format>/<print>.)

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <initializer_list>
#include <iostream>
#include <iterator>
#include <optional>
#include <ranges>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

using namespace std;

// ===== find_all: the constrained prototype and implementation (Listing 25.2/25.3) =====

template <std::forward_iterator ForwardIterator, typename Output,
          std::indirect_unary_predicate<ForwardIterator> Predicate>
Output find_all(ForwardIterator first, ForwardIterator last, Output dest, Predicate pred)
{
    for (; first != last; ++first) {
        if (invoke(pred, *first)) {
            *dest = first;
            ++dest;
        }
    }
    return dest;
}

// Modernized: sentinel + projection (Listing 25.4).
template <std::input_iterator Iter, std::sentinel_for<Iter> Sent, typename Output,
          std::indirect_unary_predicate<Iter> Predicate,
          typename Projection = std::identity>
    requires std::output_iterator<Output, Iter>
Output find_all(Iter first, Sent last, Output dest, Predicate pred, Projection proj = {})
{
    for (; first != last; ++first) {
        if (invoke(pred, invoke(proj, *first))) {
            *dest = first;
            ++dest;
        }
    }
    return dest;
}

// ===== directed_graph case study =====

namespace details {

template <typename T>
class graph_node
{
    public:
        explicit graph_node(T t);
        [[nodiscard]] const T& value() const noexcept { return m_data; }
        [[nodiscard]] const std::set<std::size_t>& get_adjacent_nodes_indices() const
        {
            return m_adjacentNodes;
        }
        void add_edge(std::size_t targetIndex) { m_adjacentNodes.insert(targetIndex); }
        bool remove_edge_to(std::size_t targetIndex)
        {
            return m_adjacentNodes.erase(targetIndex) > 0;
        }
        void remove_node_index(std::size_t nodeIndex);
    private:
        T m_data;
        std::set<std::size_t> m_adjacentNodes;
};

template <typename T>
graph_node<T>::graph_node(T t) : m_data(std::move(t)) { }

// (Book: set values cannot be modified, so convert to vector, fix up, reinsert.)
template <typename T>
void graph_node<T>::remove_node_index(std::size_t nodeIndex)
{
    std::vector<std::size_t> indices(begin(m_adjacentNodes), end(m_adjacentNodes));
    m_adjacentNodes.clear();
    for (auto&& index : indices) {
        if (index == nodeIndex) { continue; }
        m_adjacentNodes.insert(index > nodeIndex ? index - 1 : index);
    }
}

} // namespace details

template <typename T>
class directed_graph;

// Simplified bidirectional const iterator (book: const_directed_graph_iterator_impl).
template <typename DirectedGraph>
class const_directed_graph_iterator_impl
{
    public:
        using value_type = typename DirectedGraph::value_type;
        using difference_type = std::ptrdiff_t;
        using iterator_category = std::bidirectional_iterator_tag;
        using pointer = const value_type*;
        using reference = const value_type&;
        using node_container_iterator =
            typename DirectedGraph::node_container_type::const_iterator;

        const_directed_graph_iterator_impl() = default;
        explicit const_directed_graph_iterator_impl(node_container_iterator it)
            : m_nodeIterator { it } { }

        reference operator*() const { return m_nodeIterator->value(); }
        pointer operator->() const { return &m_nodeIterator->value(); }
        const_directed_graph_iterator_impl& operator++()
        {
            ++m_nodeIterator;
            return *this;
        }
        const_directed_graph_iterator_impl operator++(int)
        {
            auto oldIt { *this };
            ++*this;
            return oldIt;
        }
        const_directed_graph_iterator_impl& operator--()
        {
            --m_nodeIterator;
            return *this;
        }
        const_directed_graph_iterator_impl operator--(int)
        {
            auto oldIt { *this };
            --*this;
            return oldIt;
        }
        bool operator==(const const_directed_graph_iterator_impl&) const = default;

        node_container_iterator m_nodeIterator;
};

template <typename T>
class directed_graph
{
    public:
        using value_type = T;
        using reference = value_type&;
        using const_reference = const value_type&;
        using node_container_type = std::vector<details::graph_node<T>>;
        using iterator = const_directed_graph_iterator_impl<directed_graph>;
        using const_iterator = const_directed_graph_iterator_impl<directed_graph>;
        using size_type = std::size_t;
        using difference_type = std::ptrdiff_t;
        using reverse_iterator = std::reverse_iterator<iterator>;
        using const_reverse_iterator = std::reverse_iterator<const_iterator>;

        directed_graph() = default;
        directed_graph(std::initializer_list<T> il) { assign(std::begin(il), std::end(il)); }
        template <std::input_iterator Iter>
        directed_graph(Iter first, Iter last) { assign(first, last); }
        directed_graph(const directed_graph&) = default;
        directed_graph(directed_graph&&) noexcept = default;
        directed_graph& operator=(const directed_graph&) = default;
        directed_graph& operator=(directed_graph&&) noexcept = default;
        directed_graph& operator=(std::initializer_list<T> il)
        {
            directed_graph new_graph { il };
            swap(new_graph);
            return *this;
        }

        [[nodiscard]] size_type size() const noexcept { return m_nodes.size(); }
        [[nodiscard]] size_type max_size() const noexcept { return m_nodes.max_size(); }
        [[nodiscard]] bool empty() const noexcept { return m_nodes.empty(); }
        [[nodiscard]] const_reference operator[](size_type index) const
        {
            return m_nodes[index].value();
        }
        [[nodiscard]] const_reference at(size_type index) const
        {
            return m_nodes.at(index).value();
        }

        void clear() noexcept { m_nodes.clear(); }
        void swap(directed_graph& other) noexcept { m_nodes.swap(other.m_nodes); }

        std::pair<iterator, bool> insert(T node_value);
        iterator insert(const_iterator /*hint*/, T node_value)
        {
            return insert(std::move(node_value)).first;
        }
        template <std::input_iterator Iter>
        void insert(Iter first, Iter last)
        {
            std::copy(first, last, std::insert_iterator { *this, end() });
        }
        void insert(std::initializer_list<T> il) { insert(std::begin(il), std::end(il)); }
        template <std::ranges::input_range Range>
        void insert_range(Range&& range)
        {
            insert(std::ranges::begin(range), std::ranges::end(range));
        }

        template <std::input_iterator Iter>
        void assign(Iter first, Iter last)
        {
            clear();
            for (auto iter { first }; iter != last; ++iter) { insert(*iter); }
        }
        void assign(std::initializer_list<T> il) { assign(std::begin(il), std::end(il)); }

        size_type erase(const T& node_value);
        iterator erase(const_iterator pos);
        iterator erase(const_iterator first, const_iterator last);
        bool erase_edge(const T& from_node_value, const T& to_node_value);

        [[nodiscard]] const_iterator find(const T& node_value) const
        {
            auto iter { find_node(node_value) };
            return iter == std::end(m_nodes) ? end() : const_iterator { iter };
        }
        [[nodiscard]] bool contains(const T& node_value) const
        {
            return find_node(node_value) != std::end(m_nodes);
        }

        void insert_edge(const T& from_node_value, const T& to_node_value)
        {
            const auto& from { find_node(from_node_value) };
            const auto& to { find_node(to_node_value) };
            if (from == std::end(m_nodes) || to == std::end(m_nodes)) { return; }
            from->add_edge(get_index_of_node(to));
        }

        [[nodiscard]] std::set<T> get_adjacent_nodes_values(const T& node_value) const
        {
            auto iter { find_node(node_value) };
            if (iter == std::end(m_nodes)) { return {}; }
            return get_adjacent_nodes_values(iter->get_adjacent_nodes_indices());
        }
        // Simplified nodes_adjacent_to(): values of the adjacent nodes.
        [[nodiscard]] std::optional<std::vector<T>> nodes_adjacent_to(const T& node_value) const
        {
            auto iter { find_node(node_value) };
            if (iter == std::end(m_nodes)) { return {}; }
            auto values { get_adjacent_nodes_values(iter->get_adjacent_nodes_indices()) };
            return std::vector<T> { std::begin(values), std::end(values) };
        }

        [[nodiscard]] bool operator==(const directed_graph& rhs) const
        {
            if (m_nodes.size() != rhs.m_nodes.size()) { return false; }
            for (auto&& node : m_nodes) {
                const auto rhsNodeIter { rhs.find_node(node.value()) };
                if (rhsNodeIter == std::end(rhs.m_nodes)) { return false; }
                const auto adjacent_values_lhs { get_adjacent_nodes_values(
                    node.get_adjacent_nodes_indices()) };
                const auto adjacent_values_rhs { rhs.get_adjacent_nodes_values(
                    rhsNodeIter->get_adjacent_nodes_indices()) };
                if (adjacent_values_lhs != adjacent_values_rhs) { return false; }
            }
            return true;
        }

        iterator begin() noexcept { return iterator { std::begin(m_nodes) }; }
        iterator end() noexcept { return iterator { std::end(m_nodes) }; }
        const_iterator begin() const noexcept { return const_iterator { std::begin(m_nodes) }; }
        const_iterator end() const noexcept { return const_iterator { std::end(m_nodes) }; }
        const_iterator cbegin() const noexcept { return begin(); }
        const_iterator cend() const noexcept { return end(); }
        reverse_iterator rbegin() noexcept { return reverse_iterator { end() }; }
        reverse_iterator rend() noexcept { return reverse_iterator { begin() }; }
        const_reverse_iterator rbegin() const noexcept { return const_reverse_iterator { end() }; }
        const_reverse_iterator rend() const noexcept { return const_reverse_iterator { begin() }; }
        const_reverse_iterator crbegin() const noexcept { return rbegin(); }
        const_reverse_iterator crend() const noexcept { return rend(); }

    private:
        node_container_type m_nodes;

        template <typename> friend class const_directed_graph_iterator_impl;

        typename node_container_type::iterator find_node(const T& node_value)
        {
            return std::find_if(std::begin(m_nodes), std::end(m_nodes),
                [&node_value](const auto& node) { return node.value() == node_value; });
        }
        typename node_container_type::const_iterator find_node(const T& node_value) const
        {
            return std::find_if(std::begin(m_nodes), std::end(m_nodes),
                [&node_value](const auto& node) { return node.value() == node_value; });
        }
        std::size_t get_index_of_node(
            typename node_container_type::const_iterator node) const
        {
            return static_cast<std::size_t>(std::distance(
                std::cbegin(m_nodes), node));
        }
        void remove_all_links_to(typename node_container_type::const_iterator node)
        {
            const auto node_index { get_index_of_node(node) };
            for (auto&& one_node : m_nodes) { one_node.remove_node_index(node_index); }
        }
        std::set<T> get_adjacent_nodes_values(
            const std::set<std::size_t>& indices) const
        {
            std::set<T> values;
            for (auto&& index : indices) { values.insert(m_nodes[index].value()); }
            return values;
        }
};

template <typename T>
std::pair<typename directed_graph<T>::iterator, bool>
    directed_graph<T>::insert(T node_value)
{
    auto iter { find_node(node_value) };
    if (iter != std::end(m_nodes)) {
        // Value is already in the graph.
        return { iterator { iter }, false };
    }
    m_nodes.emplace_back(std::move(node_value));
    // Value successfully added to the graph.
    return { iterator { std::prev(std::end(m_nodes)) }, true };
}

template <typename T>
std::size_t directed_graph<T>::erase(const T& node_value)
{
    const auto iter { find_node(node_value) };
    if (iter != std::end(m_nodes)) {
        remove_all_links_to(iter);
        m_nodes.erase(iter);
        return 1;
    }
    return 0;
}

template <typename T>
typename directed_graph<T>::iterator directed_graph<T>::erase(const_iterator pos)
{
    if (pos.m_nodeIterator == std::end(m_nodes)) { return end(); }
    remove_all_links_to(pos.m_nodeIterator);
    return iterator { m_nodes.erase(pos.m_nodeIterator) };
}

template <typename T>
typename directed_graph<T>::iterator directed_graph<T>::erase(
    const_iterator first, const_iterator last)
{
    for (auto iter { first }; iter != last; ++iter) {
        remove_all_links_to(iter.m_nodeIterator);
    }
    return iterator { m_nodes.erase(first.m_nodeIterator, last.m_nodeIterator) };
}

template <typename T>
bool directed_graph<T>::erase_edge(const T& from_node_value, const T& to_node_value)
{
    const auto& from { find_node(from_node_value) };
    const auto& to { find_node(to_node_value) };
    if (from == std::end(m_nodes) || to == std::end(m_nodes)) { return false; }
    return from->remove_edge_to(get_index_of_node(to));
}

// Book: std::println-based to_dot(); iostream edition produces identical text.
template <typename T>
std::string to_dot(const directed_graph<T>& graph, std::string_view graph_name)
{
    std::ostringstream output;
    output << "digraph " << graph_name << " {\n";
    for (auto&& node : graph) {
        auto adjacent_nodes { graph.get_adjacent_nodes_values(node) };
        if (adjacent_nodes.empty()) {
            output << node << '\n';
        } else {
            for (const auto& adjacent_node : adjacent_nodes) {
                output << node << " -> " << adjacent_node << '\n';
            }
        }
    }
    output << "}";
    return std::move(output).str();
}

// ===== Exercise 25-1: transform_if =====
template <std::input_iterator Iter, typename Output, typename Predicate, typename Transform>
Output transform_if(Iter first, Iter last, Output dest, Predicate pred, Transform transform)
{
    for (; first != last; ++first, ++dest) {
        *dest = invoke(pred, *first) ? invoke(transform, *first) : *first;
    }
    return dest;
}

// ===== Exercise 25-2: generate_fibonacci (no manual loops, no recursion) =====
template <std::forward_iterator Iter>
void generate_fibonacci(Iter first, Iter last)
{
    std::generate(first, last, [a = std::uint64_t { 0 }, b = std::uint64_t { 1 }]() mutable {
        auto result { a };
        auto next { a + b };
        a = b;
        b = next;
        return result;
    });
}

int main()
{
    // find_all, legacy style (book output verbatim).
    vector<int> vec { 5, 4, 5, 4, 10, 6, 5, 8, 10 };
    vector<vector<int>::iterator> matches;
    find_all(begin(vec), end(vec), back_inserter(matches),
        [](int i) { return i == 10; });
    cout << "Found " << matches.size() << " matching elements:" << endl;
    for (const auto& it : matches) {
        cout << *it << " at position " << distance(begin(vec), it) << endl;
    }

    // find_all with a projection doubling each element (book output verbatim).
    matches.clear();
    find_all(begin(vec), end(vec), back_inserter(matches),
        [](int i) { return i == 10; },
        [](int i) { return i * 2; });
    cout << "Found " << matches.size() << " matching elements:" << endl;
    for (const auto& it : matches) {
        cout << *it << " at position " << distance(begin(vec), it) << endl;
    }

    // Using the basic directed graph (book Listing 25.28, output verbatim).
    directed_graph<int> graph;
    graph.insert(11);
    graph.insert(22);
    graph.insert(33);
    graph.insert(44);
    graph.insert(55);
    graph.insert_edge(11, 33);
    graph.insert_edge(22, 33);
    graph.insert_edge(22, 44);
    graph.insert_edge(22, 55);
    graph.insert_edge(33, 44);
    graph.insert_edge(44, 55);
    cout << to_dot(graph, "Graph1") << endl;
    graph.erase_edge(22, 44);
    graph.erase(44);
    cout << to_dot(graph, "Graph1") << endl;
    cout << "Size: " << graph.size() << endl;

    // Iterator usage (book Listing 25.31-style).
    {
        directed_graph<int> g { 11, 22, 33, 55 };
        g.insert_edge(11, 22);
        g.insert_edge(22, 33);
        g.insert_edge(22, 55);
        auto [iter22, inserted] { g.insert(22) };
        (void)iter22;
        if (!inserted) { cout << "Duplicate element." << endl; }
        cout << "Iterators:";
        for (auto iter { g.cbegin() }; iter != g.cend(); ++iter) {
            cout << " " << *iter;
        }
        cout << endl;
        cout << "Range-for:";
        for (auto& node : g) { cout << " " << node; }
        cout << endl;
        auto result { find(begin(g), end(g), 22) };
        if (result != end(g)) { cout << "find() -> node 22 found." << endl; }
        else { cout << "find() -> node 22 NOT found." << endl; }
        auto count { count_if(begin(g), end(g),
            [](const auto& node) { return node > 22; }) };
        cout << "count_if > 22: " << count << endl;
        g.erase(find(begin(g), end(g), 33));
        cout << "After erase(find 33): size " << g.size() << endl;
        cout << "Reverse:";
        for (auto iter { g.rbegin() }; iter != g.rend(); ++iter) {
            cout << " " << *iter;
        }
        cout << endl;
        // nodes_adjacent_to (book example prints neighbors of node 22).
        cout << "Adjacency list for node 22:";
        auto nodesAdjacentTo22 { g.nodes_adjacent_to(22) };
        if (!nodesAdjacentTo22.has_value()) {
            cout << "Value 22 not found." << endl;
        } else {
            for (const auto& node : *nodesAdjacentTo22) { cout << " " << node; }
            cout << endl;
        }
        // Exercise 25-3/25-4: find() and contains().
        cout << "Exercise 25-3: find(55) " << (g.find(55) != g.end() ? "found" : "NOT found") << endl;
        cout << "Exercise 25-4: contains(11) " << (g.contains(11) ? "true" : "false")
             << ", contains(99) " << (g.contains(99) ? "true" : "false") << endl;
    }

    // Additional Standard Library-like functionality.
    {
        directed_graph<int> graph2 { 11, 22, 33 };
        vector<int> moreNodes { 66, 77 };
        graph2.insert_range(moreNodes);
        cout << "After insert_range: size " << graph2.size() << endl;
        graph2 = { 66, 77, 88 };
        cout << "After initializer_list assignment: size " << graph2.size() << endl;
        auto erased { graph2.erase(77) };
        cout << "erase(77) returned " << erased << ", size " << graph2.size() << endl;
    }

    // operator== and at().
    {
        directed_graph<int> a;
        a.insert(1); a.insert(2); a.insert(3);
        a.insert_edge(1, 2);
        a.insert_edge(2, 3);
        directed_graph<int> b;
        b.insert(3); b.insert(2); b.insert(1); // different insertion order
        b.insert_edge(2, 3);
        b.insert_edge(1, 2);
        cout << "operator==: graphs " << (a == b ? "are" : "are NOT") << " equal." << endl;
        b.insert(9);
        cout << "operator==: after extra node, graphs "
             << (a == b ? "are" : "are NOT") << " equal." << endl;
        try {
            (void)a.at(99);
        } catch (const std::out_of_range&) {
            cout << "at() threw: Index out of range" << endl;
        }
    }

    // Exercise 25-1: transform_if -- copy array into vector, odd values x2.
    {
        int arr[] { 1, 2, 3, 4, 5 };
        vector<int> result;
        transform_if(begin(arr), end(arr), back_inserter(result),
            [](int i) { return i % 2 != 0; },   // predicate: odd
            [](int i) { return i * 2; });       // transform: x2
        cout << "transform_if:";
        for (auto&& i : result) { cout << " " << i; }
        cout << endl;
    }

    // Exercise 25-2: generate_fibonacci.
    {
        vector<std::uint64_t> fib(12);
        generate_fibonacci(begin(fib), end(fib));
        cout << "generate_fibonacci:";
        for (auto&& f : fib) { cout << " " << f; }
        cout << endl;
    }

    return 0;
}
