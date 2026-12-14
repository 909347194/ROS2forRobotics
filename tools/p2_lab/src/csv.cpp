#include "csv.hpp"

#include <stdexcept>

namespace odomlab {

CsvReader::CsvReader(const std::string& path) : in_(path) {
  if (!in_) throw std::runtime_error("打不开文件: " + path);
}

bool CsvReader::next(std::vector<std::string>& cols) {
  cols.clear();
  std::string line;
  if (!std::getline(in_, line)) return false;
  if (!line.empty() && line.back() == '\r') line.pop_back();
  if (line.empty()) return next(cols);      // 空行跳过

  std::size_t start = 0;
  while (true) {
    const std::size_t comma = line.find(',', start);
    if (comma == std::string::npos) {
      cols.push_back(line.substr(start));
      break;
    }
    cols.push_back(line.substr(start, comma - start));
    start = comma + 1;
  }
  return true;
}

CsvWriter::CsvWriter(const std::string& path) : out_(path) {
  if (!out_) throw std::runtime_error("写不了文件: " + path);
}

CsvWriter::~CsvWriter() {
  if (out_) out_.flush();    // 析构即落盘：不需要调用方记得 close
}

void CsvWriter::row(const std::string& line) { out_ << line << '\n'; }

}  // namespace odomlab
